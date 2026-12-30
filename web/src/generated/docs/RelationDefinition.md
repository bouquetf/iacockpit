
# RelationDefinition


## Properties

| Name | Type |
| ------------ | ------------- |
| `name` | string |
| `source` | string |
| `target` | string |
| `min` | number |
| `max` | number |
| `examples` | [Array&lt;RelationExample&gt;](RelationExample.md) |

## Example

```typescript
import type { RelationDefinition } from ''

// TODO: Update the object below with actual values
const example = {
  "name": null,
  "source": null,
  "target": null,
  "min": null,
  "max": null,
  "examples": null,
} satisfies RelationDefinition

console.log(example)

// Convert the instance to a JSON string
const exampleJSON: string = JSON.stringify(example)
console.log(exampleJSON)

// Parse the JSON string back to an object
const exampleParsed = JSON.parse(exampleJSON) as RelationDefinition
console.log(exampleParsed)
```

[[Back to top]](#relationdefinition) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
