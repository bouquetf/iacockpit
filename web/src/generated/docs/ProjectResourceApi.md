# ProjectResourceApi

All URIs are relative to *http://localhost:8080*

| Method | HTTP request | Description |
|------------- | ------------- | -------------|
| [**apiV1ProjectsGet**](ProjectResourceApi.md#apiv1projectsget) | **GET** /api/v1/projects | List |
| [**apiV1ProjectsIdGet**](ProjectResourceApi.md#apiv1projectsidget) | **GET** /api/v1/projects/{id} | Get |
| [**apiV1ProjectsIdPatch**](ProjectResourceApi.md#apiv1projectsidpatch) | **PATCH** /api/v1/projects/{id} | Patch |
| [**apiV1ProjectsPost**](ProjectResourceApi.md#apiv1projectspost) | **POST** /api/v1/projects | Create |
| [**apiV1ProjectsProfilesGet**](ProjectResourceApi.md#apiv1projectsprofilesget) | **GET** /api/v1/projects/profiles | Profiles |
| [**apiV1ProjectsProjectIdActionsGet**](ProjectResourceApi.md#apiv1projectsprojectidactionsget) | **GET** /api/v1/projects/{projectId}/actions | List Actions |
| [**apiV1ProjectsProjectIdTrackingGet**](ProjectResourceApi.md#apiv1projectsprojectidtrackingget) | **GET** /api/v1/projects/{projectId}/tracking | Read |



## apiV1ProjectsGet

> Array&lt;ProjectDTO&gt; apiV1ProjectsGet()

List

### Example

```ts
import {
  Configuration,
  ProjectResourceApi,
} from '';
import type { ApiV1ProjectsGetRequest } from '';

async function example() {
  console.log("🚀 Testing  SDK...");
  const api = new ProjectResourceApi();

  try {
    const data = await api.apiV1ProjectsGet();
    console.log(data);
  } catch (error) {
    console.error(error);
  }
}

// Run the test
example().catch(console.error);
```

### Parameters

This endpoint does not need any parameter.

### Return type

[**Array&lt;ProjectDTO&gt;**](ProjectDTO.md)

### Authorization

No authorization required

### HTTP request headers

- **Content-Type**: Not defined
- **Accept**: `application/json`


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
| **200** | OK |  -  |
| **403** | Project read permission denied |  -  |

[[Back to top]](#projectresourceapi) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)


## apiV1ProjectsIdGet

> ProjectDTO apiV1ProjectsIdGet(id)

Get

### Example

```ts
import {
  Configuration,
  ProjectResourceApi,
} from '';
import type { ApiV1ProjectsIdGetRequest } from '';

async function example() {
  console.log("🚀 Testing  SDK...");
  const api = new ProjectResourceApi();

  const body = {
    // string
    id: 38400000-8cf0-11bd-b23e-10b96e4ef00d,
  } satisfies ApiV1ProjectsIdGetRequest;

  try {
    const data = await api.apiV1ProjectsIdGet(body);
    console.log(data);
  } catch (error) {
    console.error(error);
  }
}

// Run the test
example().catch(console.error);
```

### Parameters


| Name | Type | Description  | Notes |
|------------- | ------------- | ------------- | -------------|
| **id** | `string` |  | [Defaults to `undefined`] |

### Return type

[**ProjectDTO**](ProjectDTO.md)

### Authorization

No authorization required

### HTTP request headers

- **Content-Type**: Not defined
- **Accept**: `application/json`


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
| **200** | OK |  * ETag -  <br>  |
| **403** | Project read permission denied |  -  |
| **404** | Project not found or owned by another actor |  -  |

[[Back to top]](#projectresourceapi) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)


## apiV1ProjectsIdPatch

> ProjectDTO apiV1ProjectsIdPatch(id, idempotencyKey, ifMatch, projectPatchRequest)

Patch

### Example

```ts
import {
  Configuration,
  ProjectResourceApi,
} from '';
import type { ApiV1ProjectsIdPatchRequest } from '';

async function example() {
  console.log("🚀 Testing  SDK...");
  const api = new ProjectResourceApi();

  const body = {
    // string
    id: 38400000-8cf0-11bd-b23e-10b96e4ef00d,
    // string
    idempotencyKey: idempotencyKey_example,
    // string
    ifMatch: ifMatch_example,
    // ProjectPatchRequest
    projectPatchRequest: ...,
  } satisfies ApiV1ProjectsIdPatchRequest;

  try {
    const data = await api.apiV1ProjectsIdPatch(body);
    console.log(data);
  } catch (error) {
    console.error(error);
  }
}

// Run the test
example().catch(console.error);
```

### Parameters


| Name | Type | Description  | Notes |
|------------- | ------------- | ------------- | -------------|
| **id** | `string` |  | [Defaults to `undefined`] |
| **idempotencyKey** | `string` |  | [Defaults to `undefined`] |
| **ifMatch** | `string` |  | [Defaults to `undefined`] |
| **projectPatchRequest** | [ProjectPatchRequest](ProjectPatchRequest.md) |  | |

### Return type

[**ProjectDTO**](ProjectDTO.md)

### Authorization

No authorization required

### HTTP request headers

- **Content-Type**: `application/json`
- **Accept**: `application/json`, `application/problem+json`


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
| **200** | Project updated |  * ETag -  <br>  |
| **400** | Invalid input or state transition |  -  |
| **403** | Permission denied |  -  |
| **404** | Resource not found or owned by another actor |  -  |
| **409** | Idempotency key conflict |  -  |
| **412** | Revision mismatch |  -  |
| **428** | If-Match required |  -  |

[[Back to top]](#projectresourceapi) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)


## apiV1ProjectsPost

> ProjectDTO apiV1ProjectsPost(idempotencyKey, projectCreateRequest)

Create

### Example

```ts
import {
  Configuration,
  ProjectResourceApi,
} from '';
import type { ApiV1ProjectsPostRequest } from '';

async function example() {
  console.log("🚀 Testing  SDK...");
  const api = new ProjectResourceApi();

  const body = {
    // string
    idempotencyKey: idempotencyKey_example,
    // ProjectCreateRequest
    projectCreateRequest: ...,
  } satisfies ApiV1ProjectsPostRequest;

  try {
    const data = await api.apiV1ProjectsPost(body);
    console.log(data);
  } catch (error) {
    console.error(error);
  }
}

// Run the test
example().catch(console.error);
```

### Parameters


| Name | Type | Description  | Notes |
|------------- | ------------- | ------------- | -------------|
| **idempotencyKey** | `string` |  | [Defaults to `undefined`] |
| **projectCreateRequest** | [ProjectCreateRequest](ProjectCreateRequest.md) |  | |

### Return type

[**ProjectDTO**](ProjectDTO.md)

### Authorization

No authorization required

### HTTP request headers

- **Content-Type**: `application/json`
- **Accept**: `application/json`, `application/problem+json`


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
| **201** | Project created |  * ETag -  <br>  * Location -  <br>  |
| **400** | Invalid input or state transition |  -  |
| **403** | Permission denied |  -  |
| **409** | Idempotency key conflict |  -  |
| **404** | Replay outside the current actor\&#39;s scope |  -  |

[[Back to top]](#projectresourceapi) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)


## apiV1ProjectsProfilesGet

> ProfileChoices apiV1ProjectsProfilesGet(projectId)

Profiles

### Example

```ts
import {
  Configuration,
  ProjectResourceApi,
} from '';
import type { ApiV1ProjectsProfilesGetRequest } from '';

async function example() {
  console.log("🚀 Testing  SDK...");
  const api = new ProjectResourceApi();

  const body = {
    // string (optional)
    projectId: 38400000-8cf0-11bd-b23e-10b96e4ef00d,
  } satisfies ApiV1ProjectsProfilesGetRequest;

  try {
    const data = await api.apiV1ProjectsProfilesGet(body);
    console.log(data);
  } catch (error) {
    console.error(error);
  }
}

// Run the test
example().catch(console.error);
```

### Parameters


| Name | Type | Description  | Notes |
|------------- | ------------- | ------------- | -------------|
| **projectId** | `string` |  | [Optional] [Defaults to `undefined`] |

### Return type

[**ProfileChoices**](ProfileChoices.md)

### Authorization

No authorization required

### HTTP request headers

- **Content-Type**: Not defined
- **Accept**: `application/json`


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
| **200** | Compatible profiles |  -  |
| **403** | Project read permission denied |  -  |
| **404** | Project not found or owned by another actor |  -  |

[[Back to top]](#projectresourceapi) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)


## apiV1ProjectsProjectIdActionsGet

> Array&lt;ActionDTO&gt; apiV1ProjectsProjectIdActionsGet(projectId, includeLinked)

List Actions

### Example

```ts
import {
  Configuration,
  ProjectResourceApi,
} from '';
import type { ApiV1ProjectsProjectIdActionsGetRequest } from '';

async function example() {
  console.log("🚀 Testing  SDK...");
  const api = new ProjectResourceApi();

  const body = {
    // string
    projectId: 38400000-8cf0-11bd-b23e-10b96e4ef00d,
    // boolean (optional)
    includeLinked: true,
  } satisfies ApiV1ProjectsProjectIdActionsGetRequest;

  try {
    const data = await api.apiV1ProjectsProjectIdActionsGet(body);
    console.log(data);
  } catch (error) {
    console.error(error);
  }
}

// Run the test
example().catch(console.error);
```

### Parameters


| Name | Type | Description  | Notes |
|------------- | ------------- | ------------- | -------------|
| **projectId** | `string` |  | [Defaults to `undefined`] |
| **includeLinked** | `boolean` |  | [Optional] [Defaults to `false`] |

### Return type

[**Array&lt;ActionDTO&gt;**](ActionDTO.md)

### Authorization

No authorization required

### HTTP request headers

- **Content-Type**: Not defined
- **Accept**: `application/json`


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
| **200** | OK |  -  |
| **403** | Project or action read permission denied |  -  |
| **404** | Project not found or owned by another actor |  -  |

[[Back to top]](#projectresourceapi) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)


## apiV1ProjectsProjectIdTrackingGet

> TrackingSnapshot apiV1ProjectsProjectIdTrackingGet(projectId)

Read

### Example

```ts
import {
  Configuration,
  ProjectResourceApi,
} from '';
import type { ApiV1ProjectsProjectIdTrackingGetRequest } from '';

async function example() {
  console.log("🚀 Testing  SDK...");
  const api = new ProjectResourceApi();

  const body = {
    // string
    projectId: 38400000-8cf0-11bd-b23e-10b96e4ef00d,
  } satisfies ApiV1ProjectsProjectIdTrackingGetRequest;

  try {
    const data = await api.apiV1ProjectsProjectIdTrackingGet(body);
    console.log(data);
  } catch (error) {
    console.error(error);
  }
}

// Run the test
example().catch(console.error);
```

### Parameters


| Name | Type | Description  | Notes |
|------------- | ------------- | ------------- | -------------|
| **projectId** | `string` |  | [Defaults to `undefined`] |

### Return type

[**TrackingSnapshot**](TrackingSnapshot.md)

### Authorization

No authorization required

### HTTP request headers

- **Content-Type**: Not defined
- **Accept**: `application/json`


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
| **200** | Project snapshot |  -  |
| **403** | Project read permission denied |  -  |
| **404** | Project or tracking unavailable |  -  |
| **503** | Tracking temporarily unavailable |  -  |

[[Back to top]](#projectresourceapi) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
