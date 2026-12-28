
# ProfileAgent


## Properties

| Name | Type |
| ------------ | ------------- |
| `id` | string |
| `capability` | string |
| `input` | string |
| `output` | string |
| `resource` | string |
| `skill` | string |
| `model` | string |
| `harness` | string |

## Example

```typescript
import type { ProfileAgent } from ''

// TODO: Update the object below with actual values
const example = {
  "id": null,
  "capability": null,
  "input": null,
  "output": null,
  "resource": null,
  "skill": null,
  "model": null,
  "harness": null,
} satisfies ProfileAgent

console.log(example)

// Convert the instance to a JSON string
const exampleJSON: string = JSON.stringify(example)
console.log(exampleJSON)

// Parse the JSON string back to an object
const exampleParsed = JSON.parse(exampleJSON) as ProfileAgent
console.log(exampleParsed)
```

[[Back to top]](#profileagent) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
