
# ActionPatchRequest


## Properties

| Name | Type |
| ------------ | ------------- |
| `title` | string |
| `description` | string |
| `state` | [ActionState](ActionState.md) |
| `primaryProjectId` | string |
| `schedule` | [ActionPlanningDTO](ActionPlanningDTO.md) |

## Example

```typescript
import type { ActionPatchRequest } from ''

// TODO: Update the object below with actual values
const example = {
  "title": null,
  "description": null,
  "state": null,
  "primaryProjectId": null,
  "schedule": null,
} satisfies ActionPatchRequest

console.log(example)

// Convert the instance to a JSON string
const exampleJSON: string = JSON.stringify(example)
console.log(exampleJSON)

// Parse the JSON string back to an object
const exampleParsed = JSON.parse(exampleJSON) as ActionPatchRequest
console.log(exampleParsed)
```

[[Back to top]](#actionpatchrequest) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
