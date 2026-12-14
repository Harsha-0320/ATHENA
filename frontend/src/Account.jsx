import React,{useState} from 'react'

export async function accountRequest(api,route,body,token){
 const headers={'Content-Type':'application/json'}
 if(token)headers.Authorization='Bearer '+token
 const res=await fetch(api+'/api/account/'+route,{method:'POST',credentials:'include',headers,body:JSON.stringify(body),signal:AbortSignal.timeout(15000)})
 const data=await res.json()
 if(!res.ok)throw Error(typeof data.detail==='string'?data.detail:'Check your account details and backend setup.')
 return data
}

export function Account({api,user,change,memory,setMemory,locked}){
 const [error,setError]=useState('')
 const [pending,setPending]=useState(false)
 async function submit(event){
   event.preventDefault()
   const action=event.nativeEvent.submitter?.value||'login'
   const body=Object.fromEntries(new FormData(event.currentTarget))
   setPending(true)
   setError('')
   try{
     const data=await accountRequest(api,action,body,user?.token)
     change(action==='logout'?null:data)
   }catch(e){setError(e.message)}
   finally{setPending(false)}
 }
 return <form className="account" onSubmit={submit}>
   <fieldset disabled={pending||locked}>
   <legend>{user?'Signed in as '+user.username:'Optional account · Guest mode'}</legend>
   {user?<><label>Learning note · used in future answers
     <textarea maxLength={500} value={memory} onChange={e=>setMemory(e.target.value)} placeholder="I am learning Java and prefer examples."/>
   </label>
   <button type="button" onClick={()=>setMemory('')}>Clear note</button> <button value="logout">Sign out</button>
   <p className="muted tiny">Save preferences below to apply changes, including clearing your note.</p></>:<>
   <label>Username<input required name="username" pattern="[A-Za-z0-9_]{3,32}" autoComplete="username" placeholder="3–32 letters, numbers or _"/></label>
   <label>Password<input required type="password" name="password" minLength={10} maxLength={128} autoComplete="current-password" placeholder="10 or more characters"/></label>
   <button value="login">Sign in</button> <button value="register">Create account</button></>}
   </fieldset>
   {error&&<p role="alert">{error}</p>}
 </form>
}
