
# ModelDraft


## Properties

| Name | Type |
| ------------ | ------------- |
| `id` | string |
| `projectId` | string |
| `revision` | number |
| `name` | string |
| `types` | [Array&lt;DraftType&gt;](DraftType.md) |
| `relations` | [Array&lt;DraftRelation&gt;](DraftRelation.md) |

## Example

```typescript
import type { ModelDraft } from ''

// TODO: Update the object below with actual values
const example = {
  "id": null,
  "projectId": null,
  "revision": null,
  "name": null,
  "types": null,
  "relations": null,
} satisfies ModelDraft

console.log(example)

// Convert the instance to a JSON string
const exampleJSON: string = JSON.stringify(example)
console.log(exampleJSON)

// Parse the JSON string back to an object
const exampleParsed = JSON.parse(exampleJSON) as ModelDraft
console.log(exampleParsed)
```

[[Back to top]](#modeldraft) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
