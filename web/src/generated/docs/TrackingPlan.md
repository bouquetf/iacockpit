
# TrackingPlan


## Properties

| Name | Type |
| ------------ | ------------- |
| `id` | string |
| `criteria` | Array&lt;string&gt; |
| `dependencies` | Array&lt;string&gt; |
| `milestones` | Array&lt;string&gt; |
| `tasks` | Array&lt;string&gt; |
| `deferred` | boolean |

## Example

```typescript
import type { TrackingPlan } from ''

// TODO: Update the object below with actual values
const example = {
  "id": null,
  "criteria": null,
  "dependencies": null,
  "milestones": null,
  "tasks": null,
  "deferred": null,
} satisfies TrackingPlan

console.log(example)

// Convert the instance to a JSON string
const exampleJSON: string = JSON.stringify(example)
console.log(exampleJSON)

// Parse the JSON string back to an object
const exampleParsed = JSON.parse(exampleJSON) as TrackingPlan
console.log(exampleParsed)
```

[[Back to top]](#trackingplan) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
