/** 语音接口 */
import { request, uploadFile } from '@/services/request.js'

/** 语音转文字 */
export function speechToText(filePath) {
  return uploadFile({
    url: '/api/speech-to-text',
    filePath,
    name: 'audio',
    loadingText: '识别中...',
  })
}

/** 文字转语音 */
export function textToSpeech(text) {
  return request({
    url: '/api/text-to-speech',
    method: 'POST',
    data: { text },
    showLoading: false,
  })
}
