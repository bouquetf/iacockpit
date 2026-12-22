
# ActionDTO


## Properties

| Name | Type |
| ------------ | ------------- |
| `id` | string |
| `title` | string |
| `description` | string |
| `state` | [ActionState](ActionState.md) |
| `primaryProjectId` | string |
| `revision` | number |
| `createdAt` | Date |
| `updatedAt` | Date |
| `schedule` | [ActionPlanningDTO](ActionPlanningDTO.md) |

## Example

```typescript
import type { ActionDTO } from ''

// TODO: Update the object below with actual values
const example = {
  "id": null,
  "title": null,
  "description": null,
  "state": null,
  "primaryProjectId": null,
  "revision": null,
  "createdAt": null,
  "updatedAt": null,
  "schedule": null,
} satisfies ActionDTO

console.log(example)

// Convert the instance to a JSON string
const exampleJSON: string = JSON.stringify(example)
console.log(exampleJSON)

// Parse the JSON string back to an object
const exampleParsed = JSON.parse(exampleJSON) as ActionDTO
console.log(exampleParsed)
```

[[Back to top]](#actiondto) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
