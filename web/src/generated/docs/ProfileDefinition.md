
# ProfileDefinition


## Properties

| Name | Type |
| ------------ | ------------- |
| `name` | string |
| `projectId` | string |
| `steps` | Array&lt;string&gt; |
| `review` | string |
| `decision` | string |
| `proposer` | [ProfileAgent](ProfileAgent.md) |
| `verifier` | [ProfileAgent](ProfileAgent.md) |

## Example

```typescript
import type { ProfileDefinition } from ''

// TODO: Update the object below with actual values
const example = {
  "name": null,
  "projectId": null,
  "steps": null,
  "review": null,
  "decision": null,
  "proposer": null,
  "verifier": null,
} satisfies ProfileDefinition

console.log(example)

// Convert the instance to a JSON string
const exampleJSON: string = JSON.stringify(example)
console.log(exampleJSON)

// Parse the JSON string back to an object
const exampleParsed = JSON.parse(exampleJSON) as ProfileDefinition
console.log(exampleParsed)
```

[[Back to top]](#profiledefinition) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
