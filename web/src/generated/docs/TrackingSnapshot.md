
# TrackingSnapshot


## Properties

| Name | Type |
| ------------ | ------------- |
| `projectId` | string |
| `collectedAt` | number |
| `baselineAt` | number |
| `baseline` | [Array&lt;TrackingPlan&gt;](TrackingPlan.md) |
| `stories` | [Array&lt;TrackingStory&gt;](TrackingStory.md) |

## Example

```typescript
import type { TrackingSnapshot } from ''

// TODO: Update the object below with actual values
const example = {
  "projectId": null,
  "collectedAt": null,
  "baselineAt": null,
  "baseline": null,
  "stories": null,
} satisfies TrackingSnapshot

console.log(example)

// Convert the instance to a JSON string
const exampleJSON: string = JSON.stringify(example)
console.log(exampleJSON)

// Parse the JSON string back to an object
const exampleParsed = JSON.parse(exampleJSON) as TrackingSnapshot
console.log(exampleParsed)
```

[[Back to top]](#trackingsnapshot) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
