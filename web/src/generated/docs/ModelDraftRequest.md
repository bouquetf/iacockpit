
# ModelDraftRequest


## Properties

| Name | Type |
| ------------ | ------------- |
| `name` | string |
| `types` | [Array&lt;TypeDefinition&gt;](TypeDefinition.md) |

## Example

```typescript
import type { ModelDraftRequest } from ''

// TODO: Update the object below with actual values
const example = {
  "name": null,
  "types": null,
} satisfies ModelDraftRequest

console.log(example)

// Convert the instance to a JSON string
const exampleJSON: string = JSON.stringify(example)
console.log(exampleJSON)

// Parse the JSON string back to an object
const exampleParsed = JSON.parse(exampleJSON) as ModelDraftRequest
console.log(exampleParsed)
```

[[Back to top]](#modeldraftrequest) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
