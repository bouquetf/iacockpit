
# TrackingStory


## Properties

| Name | Type |
| ------------ | ------------- |
| `plan` | [TrackingPlan](TrackingPlan.md) |
| `cycle` | string |
| `attempt` | number |
| `revision` | string |
| `completed` | Array&lt;string&gt; |
| `receipts` | Array&lt;string&gt; |
| `audit` | string |
| `verdict` | string |
| `checks` | string |
| `integrated` | boolean |
| `preview` | string |
| `expiresAt` | number |
| `evidence` | [Array&lt;TrackingEvidence&gt;](TrackingEvidence.md) |
| `baseRevision` | string |
| `integrationRevision` | string |
| `cycleVerdict` | string |

## Example

```typescript
import type { TrackingStory } from ''

// TODO: Update the object below with actual values
const example = {
  "plan": null,
  "cycle": null,
  "attempt": null,
  "revision": null,
  "completed": null,
  "receipts": null,
  "audit": null,
  "verdict": null,
  "checks": null,
  "integrated": null,
  "preview": null,
  "expiresAt": null,
  "evidence": null,
  "baseRevision": null,
  "integrationRevision": null,
  "cycleVerdict": null,
} satisfies TrackingStory

console.log(example)

// Convert the instance to a JSON string
const exampleJSON: string = JSON.stringify(example)
console.log(exampleJSON)

// Parse the JSON string back to an object
const exampleParsed = JSON.parse(exampleJSON) as TrackingStory
console.log(exampleParsed)
```

[[Back to top]](#trackingstory) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
