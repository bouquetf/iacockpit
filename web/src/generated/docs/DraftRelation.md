
# DraftRelation


## Properties

| Name | Type |
| ------------ | ------------- |
| `id` | string |
| `name` | string |
| `sourceTypeId` | string |
| `targetTypeId` | string |
| `min` | number |
| `max` | number |
| `examples` | [Array&lt;RelationExample&gt;](RelationExample.md) |

## Example

```typescript
import type { DraftRelation } from ''

// TODO: Update the object below with actual values
const example = {
  "id": null,
  "name": null,
  "sourceTypeId": null,
  "targetTypeId": null,
  "min": null,
  "max": null,
  "examples": null,
} satisfies DraftRelation

console.log(example)

// Convert the instance to a JSON string
const exampleJSON: string = JSON.stringify(example)
console.log(exampleJSON)

// Parse the JSON string back to an object
const exampleParsed = JSON.parse(exampleJSON) as DraftRelation
console.log(exampleParsed)
```

[[Back to top]](#draftrelation) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
