
# DraftProperty


## Properties

| Name | Type |
| ------------ | ------------- |
| `id` | string |
| `name` | string |
| `kind` | [PropertyKind](PropertyKind.md) |
| `required` | boolean |
| `options` | Array&lt;string&gt; |

## Example

```typescript
import type { DraftProperty } from ''

// TODO: Update the object below with actual values
const example = {
  "id": null,
  "name": null,
  "kind": null,
  "required": null,
  "options": null,
} satisfies DraftProperty

console.log(example)

// Convert the instance to a JSON string
const exampleJSON: string = JSON.stringify(example)
console.log(exampleJSON)

// Parse the JSON string back to an object
const exampleParsed = JSON.parse(exampleJSON) as DraftProperty
console.log(exampleParsed)
```

[[Back to top]](#draftproperty) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
