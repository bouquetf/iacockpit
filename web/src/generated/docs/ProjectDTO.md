
# ProjectDTO


## Properties

| Name | Type |
| ------------ | ------------- |
| `id` | string |
| `name` | string |
| `description` | string |
| `status` | [ProjectStatus](ProjectStatus.md) |
| `revision` | number |
| `ownerId` | string |
| `createdAt` | Date |
| `updatedAt` | Date |
| `profile` | [ProjectProfile](ProjectProfile.md) |

## Example

```typescript
import type { ProjectDTO } from ''

// TODO: Update the object below with actual values
const example = {
  "id": null,
  "name": null,
  "description": null,
  "status": null,
  "revision": null,
  "ownerId": null,
  "createdAt": null,
  "updatedAt": null,
  "profile": null,
} satisfies ProjectDTO

console.log(example)

// Convert the instance to a JSON string
const exampleJSON: string = JSON.stringify(example)
console.log(exampleJSON)

// Parse the JSON string back to an object
const exampleParsed = JSON.parse(exampleJSON) as ProjectDTO
console.log(exampleParsed)
```

[[Back to top]](#projectdto) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
