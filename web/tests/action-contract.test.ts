import { expectTypeOf, test } from 'vitest'
import type { ActionDTO, ActionResourceApi } from '@/generated'

test('action edits and link changes require the current ETag', () => {
  const id = 'action'
  const projectId = 'project'
  const ifMatch = '"0"'
  expectTypeOf<ActionResourceApi['apiV1ActionsPost']>().toBeCallableWith({
    idempotencyKey: 'create', actionCreateRequest: { title: 'Initial' },
  })
  const edit = { id, idempotencyKey: 'edit', actionPatchRequest: { title: 'Edited' } }
  const add = { id, idempotencyKey: 'add', actionProjectLinkRequest: { projectId } }
  const remove = { id, idempotencyKey: 'remove', projectId }
  expectTypeOf<ActionResourceApi['apiV1ActionsIdPatch']>().toBeCallableWith({ ...edit, ifMatch })
  expectTypeOf<ActionResourceApi['apiV1ActionsIdProjectLinksPost']>().toBeCallableWith({ ...add, ifMatch })
  expectTypeOf<ActionResourceApi['apiV1ActionsIdProjectLinksProjectIdDelete']>().toBeCallableWith({ ...remove, ifMatch })
  // @ts-expect-error Editing an action requires its current ETag.
  expectTypeOf<ActionResourceApi['apiV1ActionsIdPatch']>().toBeCallableWith(edit)
  // @ts-expect-error Adding a link requires the action ETag.
  expectTypeOf<ActionResourceApi['apiV1ActionsIdProjectLinksPost']>().toBeCallableWith(add)
  // @ts-expect-error Removing a link requires the action ETag.
  expectTypeOf<ActionResourceApi['apiV1ActionsIdProjectLinksProjectIdDelete']>().toBeCallableWith(remove)
})

test('generated action methods distinguish JSON responses from empty links', () => {
  type Result<K extends keyof ActionResourceApi> = Awaited<ReturnType<ActionResourceApi[K]>>
  expectTypeOf<Result<'apiV1ActionsIdGet'>>().toEqualTypeOf<ActionDTO>()
  expectTypeOf<Result<'apiV1ActionsIdPatch'>>().toEqualTypeOf<ActionDTO>()
  expectTypeOf<Result<'apiV1ActionsPost'>>().toEqualTypeOf<ActionDTO>()
  expectTypeOf<Result<'apiV1ActionsIdProjectLinksPost'>>().toEqualTypeOf<void>()
  expectTypeOf<Result<'apiV1ActionsIdProjectLinksProjectIdDelete'>>().toEqualTypeOf<void>()
})
