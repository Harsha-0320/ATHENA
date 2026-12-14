import {createWorker} from 'tesseract.js'
import workerPath from 'tesseract.js/dist/worker.min.js?url'
import corePath from 'tesseract.js-core/tesseract-core-lstm.wasm.js?url'
import english from '@tesseract.js-data/eng/4.0.0_best_int/eng.traineddata.gz?url'

export async function imageText(file){
 const image=await createImageBitmap(file)
 try{
   if(image.width*image.height>16000000)throw Error('Resize this image to 16 megapixels or less.')
 }finally{image.close()}
 const langPath=new URL('.',new URL(english,location.href)).href
 const worker=await createWorker('eng',1,{workerPath,corePath,langPath,cacheMethod:'none'})
 try{
   const {data:{text}}=await worker.recognize(file)
   if(!text.trim())throw Error('No readable English text. Try a clearer image.')
   return new Blob([text],{type:'text/plain'})
 }finally{await worker.terminate()}
}
