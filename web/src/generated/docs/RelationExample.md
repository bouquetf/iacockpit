
# RelationExample

Local example labels for one source and its distinct targets.

## Properties

| Name | Type |
| ------------ | ------------- |
| `source` | string |
| `targets` | Array&lt;string&gt; |

## Example

```typescript
import type { RelationExample } from ''

// TODO: Update the object below with actual values
const example = {
  "source": null,
  "targets": null,
} satisfies RelationExample

console.log(example)

// Convert the instance to a JSON string
const exampleJSON: string = JSON.stringify(example)
console.log(exampleJSON)

// Parse the JSON string back to an object
const exampleParsed = JSON.parse(exampleJSON) as RelationExample
console.log(exampleParsed)
```

[[Back to top]](#relationexample) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
