"""Local curriculum pilot. Edges are teaching choices, not inferred facts."""
import re
import networkx as nx

# Topic, prerequisites, alternative names, practice task
CURRICULUM = [
    ("Series", (), ("pandas series",), "Build a labelled column and retrieve a value by label."),
    ("DataFrame", (), ("data frame", "pandas dataframe", "dataframes"), "Create a table with department and marks columns. Inspect its shape."),
    ("Column selection", ("DataFrame",), ("select columns", "selecting columns"), "Select only the department and marks columns."),
    ("Filtering", ("Column selection",), ("filter rows", "boolean indexing"), "Keep only rows with marks above 60."),
    ("GroupBy", ("Column selection",), ("group by in pandas", "grouping", "dataframe.groupby"), "Group marks by department and inspect the group sizes."),
    ("Aggregation", ("GroupBy",), ("agg", "aggregations"), "Calculate the mean marks for each department."),
    ("dropna", ("DataFrame",), ("dataframe.dropna",), "Remove incomplete rows and compare the row counts."),
    ("fillna", ("DataFrame",), ("dataframe.fillna",), "Replace missing marks and explain how that changes the mean."),
    ("Pandas merge", ("Column selection",), ("merge", "pd.merge"), "Combine two tables by student ID and check for duplicate keys."),
    ("SQL SELECT", (), ("select statement",), "Return two named columns from a student table."),
    ("SQL WHERE", ("SQL SELECT",), ("where clause",), "Retrieve students with marks above 60."),
    ("SQL GROUP BY", ("SQL SELECT",), ("group by",), "Count students by department using SQL."),
    ("SQL JOIN", ("SQL SELECT",), ("joins", "sql joins", "inner join", "left join"), "Join students to departments and identify unmatched rows."),
    ("Java classes", (), ("java class",), "Create a Student class and instantiate two students."),
    ("Java strings", ("Java classes",), ("java string", "string manipulation"), "Compare two strings by value and locate a substring."),
    ("StringBuilder", ("Java strings",), ("string builder",), "Append three values and reverse the result."),
    ("Regular expressions", ("Java strings",), ("regex", "pattern and matcher"), "Find all dates in a string and test an invalid date."),
    ("Java collections", ("Java interfaces",), ("collections framework",), "Choose a List or Set for a set of student IDs and explain why."),
    ("ArrayList", ("Java collections",), ("array list",), "Add and remove student names while preserving order."),
    ("HashSet", ("Java collections",), ("hash set",), "Deduplicate IDs and compare the result with a List."),
    ("ListIterator", ("ArrayList",), ("list iterator",), "Traverse a list in both directions."),
    ("Stack", (), ("lifo",), "Trace push and pop operations on three values."),
    ("Queue", (), ("fifo",), "Trace arrival and service order for three jobs."),
    ("Breadth first search", ("Queue",), ("bfs", "breadth-first search"), "Trace the queue while visiting graph nodes by level."),
    ("Depth first search", ("Stack",), ("dfs", "depth-first search"), "Trace the stack during graph traversal."),
    ("SQL HAVING", ("SQL GROUP BY",), ("having clause",), "Keep departments with at least three students."),
    ("Java interfaces", ("Java classes",), ("java interface",), "Define a repository interface and implement it in memory."),
    ("Dependency injection", ("Java interfaces",), ("constructor injection",), "Pass a repository to a service through its constructor."),
    ("Spring Boot", ("Dependency injection",), ("springboot",), "Run a small Spring application and locate its entry point."),
    ("REST controller", ("Spring Boot",), ("restcontroller", "rest api with spring boot"), "Expose a GET endpoint that returns a student."),
    ("JDBC", ("Java classes", "SQL SELECT"), (), "Read one database row with a parameterized query."),
    ("JdbcTemplate", ("JDBC", "Spring Boot"), ("jdbc template",), "Inject JdbcTemplate and map a query result to a Student."),
]


def curriculum(entries):
    graph = nx.DiGraph()
    for name, _, aliases, task in entries:
        graph.add_node(name, aliases=(name.lower(), *aliases), task=task)
    for name, parents, _, _ in entries:
        for parent in parents:
            if parent not in graph:
                raise ValueError("Unknown prerequisite")
            graph.add_edge(parent, name)
    if not nx.is_directed_acyclic_graph(graph):
        raise ValueError("Prerequisite cycle")
    return graph


GRAPH = curriculum(CURRICULUM)
TRACKS = {"pandas": "Aggregation", "sql": "SQL JOIN", "java": "Java interfaces"}


def match(text, goal=False):
    text = " ".join(text.casefold().replace("()", "").split())
    if re.search(r"\bgroup\s*by\b",text):
        if re.search(r"\bpandas\b",text):
            return "GroupBy"
        if re.search(r"\bsql\b",text):
            return "SQL GROUP BY"
    matches = []
    for name, props in GRAPH.nodes(data=True):
        for alias in props["aliases"]:
            if alias == text or (goal and re.search(r"(?<!\w)"+re.escape(alias)+r"(?!\w)", text)):
                matches.append((len(alias), name))
    return max(matches)[1] if matches else None


def plan(goal, rows):
    # Rows are profile summaries, never raw quiz material or evidence hashes.
    evidence = {}
    for row in sorted(rows, key=lambda r:r["probability"]):
        topic = match(row["name"]) or row["name"]
        evidence.setdefault(topic, row)
    target = match(goal, goal=True)
    track = next((t for t in TRACKS if re.search(r"\b"+t+r"\b", goal.lower())), None)
    candidates = [k for k,r in evidence.items() if r["category"] != "strong"]
    if not target and track:
        related = {"pandas": {"Series", "DataFrame", "Column selection", "Filtering", "GroupBy", "Aggregation", "dropna", "fillna", "Pandas merge"},
                   "java": nx.ancestors(GRAPH,"JdbcTemplate") | nx.descendants(GRAPH,"Java classes"),
                   "sql": {n for n in GRAPH if n.startswith("SQL ")}}
        target = next((k for k in candidates if k in related[track]), TRACKS[track])
    if target:
        reason = "Based on your saved goal"
    elif candidates:
        target = candidates[0]
        reason = "Lowest estimated recall" if not goal else "Goal outside the map · lowest estimated recall"
    else:
        return None

    mapped = target in GRAPH
    nodes = nx.ancestors(GRAPH,target) | {target} if mapped else {target}
    graph = GRAPH.subgraph(nodes) if mapped else nx.DiGraph()
    if not mapped:
        graph.add_node(target,task="Review the source passage, then explain the term using a new example.")
    def priority(name):
        row = evidence.get(name)
        return (row["probability"] if row else .5, name)

    steps = []
    for name in nx.lexicographical_topological_sort(graph,key=priority):
        row = evidence.get(name)
        steps.append(dict(name=name, requires=sorted(graph.predecessors(name)),
                          task=graph.nodes[name]["task"],
                          state=row["category"] if row else "untested",
                          probability=row["probability"] if row else None))
    return dict(target=target, reason=reason, mapped=mapped, steps=steps)
