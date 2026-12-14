// The OCR worker requests the exact filename eng.traineddata.gz.
export default {
 build:{rollupOptions:{output:{
   assetFileNames:asset=>asset.names.includes('eng.traineddata.gz')
     ? 'assets/eng.traineddata.gz' : 'assets/[name]-[hash][extname]'
 }}}
}
