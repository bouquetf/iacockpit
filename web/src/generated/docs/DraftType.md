
# DraftType


## Properties

| Name | Type |
| ------------ | ------------- |
| `id` | string |
| `name` | string |
| `properties` | [Array&lt;DraftProperty&gt;](DraftProperty.md) |

## Example

```typescript
import type { DraftType } from ''

// TODO: Update the object below with actual values
const example = {
  "id": null,
  "name": null,
  "properties": null,
} satisfies DraftType

console.log(example)

// Convert the instance to a JSON string
const exampleJSON: string = JSON.stringify(example)
console.log(exampleJSON)

// Parse the JSON string back to an object
const exampleParsed = JSON.parse(exampleJSON) as DraftType
console.log(exampleParsed)
```

[[Back to top]](#drafttype) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
