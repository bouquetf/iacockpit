import { Configuration, ProjectResourceApi, ActionResourceApi, LocalChatResourceApi } from './generated'

const configuration = new Configuration({
  basePath: '', // Use current origin
})

export const projectApi = new ProjectResourceApi(configuration)
export const actionApi = new ActionResourceApi(configuration)
export const chatApi = new LocalChatResourceApi(configuration)

export const generateIdempotencyKey = () => crypto.randomUUID()
