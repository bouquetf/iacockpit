import { Configuration, ProjectResourceApi, ActionResourceApi } from './generated'

const configuration = new Configuration({
  basePath: '', // Use current origin
})

export const projectApi = new ProjectResourceApi(configuration)
export const actionApi = new ActionResourceApi(configuration)

export const generateIdempotencyKey = () => crypto.randomUUID()
