
# InputProblem


## Properties

| Name | Type |
| ------------ | ------------- |
| `type` | string |
| `title` | string |
| `status` | number |
| `detail` | string |
| `errors` | [Array&lt;FieldError&gt;](FieldError.md) |

## Example

```typescript
import type { InputProblem } from ''

// TODO: Update the object below with actual values
const example = {
  "type": null,
  "title": null,
  "status": null,
  "detail": null,
  "errors": null,
} satisfies InputProblem

console.log(example)

// Convert the instance to a JSON string
const exampleJSON: string = JSON.stringify(example)
console.log(exampleJSON)

// Parse the JSON string back to an object
const exampleParsed = JSON.parse(exampleJSON) as InputProblem
console.log(exampleParsed)
```

[[Back to top]](#inputproblem) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
