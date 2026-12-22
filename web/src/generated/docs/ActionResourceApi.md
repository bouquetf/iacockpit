# ActionResourceApi

All URIs are relative to *http://localhost:8080*

| Method | HTTP request | Description |
|------------- | ------------- | -------------|
| [**apiV1ActionsIdGet**](ActionResourceApi.md#apiv1actionsidget) | **GET** /api/v1/actions/{id} | Get |
| [**apiV1ActionsIdPatch**](ActionResourceApi.md#apiv1actionsidpatch) | **PATCH** /api/v1/actions/{id} | Patch |
| [**apiV1ActionsIdProjectLinksPost**](ActionResourceApi.md#apiv1actionsidprojectlinkspost) | **POST** /api/v1/actions/{id}/project-links | Add Link |
| [**apiV1ActionsIdProjectLinksProjectIdDelete**](ActionResourceApi.md#apiv1actionsidprojectlinksprojectiddelete) | **DELETE** /api/v1/actions/{id}/project-links/{projectId} | Remove Link |
| [**apiV1ActionsPost**](ActionResourceApi.md#apiv1actionspost) | **POST** /api/v1/actions | Create |



## apiV1ActionsIdGet

> ActionDTO apiV1ActionsIdGet(id)

Get

### Example

```ts
import {
  Configuration,
  ActionResourceApi,
} from '';
import type { ApiV1ActionsIdGetRequest } from '';

async function example() {
  console.log("🚀 Testing  SDK...");
  const api = new ActionResourceApi();

  const body = {
    // string
    id: 38400000-8cf0-11bd-b23e-10b96e4ef00d,
  } satisfies ApiV1ActionsIdGetRequest;

  try {
    const data = await api.apiV1ActionsIdGet(body);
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

[**ActionDTO**](ActionDTO.md)

### Authorization

No authorization required

### HTTP request headers

- **Content-Type**: Not defined
- **Accept**: `application/json`


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
| **403** | Action read permission denied |  -  |
| **404** | Action not found or owned by another actor |  -  |
| **200** | Current action |  * ETag -  <br>  |

[[Back to top]](#actionresourceapi) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)


## apiV1ActionsIdPatch

> ActionDTO apiV1ActionsIdPatch(id, idempotencyKey, ifMatch, actionPatchRequest)

Patch

### Example

```ts
import {
  Configuration,
  ActionResourceApi,
} from '';
import type { ApiV1ActionsIdPatchRequest } from '';

async function example() {
  console.log("🚀 Testing  SDK...");
  const api = new ActionResourceApi();

  const body = {
    // string
    id: 38400000-8cf0-11bd-b23e-10b96e4ef00d,
    // string
    idempotencyKey: idempotencyKey_example,
    // string
    ifMatch: ifMatch_example,
    // ActionPatchRequest
    actionPatchRequest: ...,
  } satisfies ApiV1ActionsIdPatchRequest;

  try {
    const data = await api.apiV1ActionsIdPatch(body);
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
| **actionPatchRequest** | [ActionPatchRequest](ActionPatchRequest.md) |  | |

### Return type

[**ActionDTO**](ActionDTO.md)

### Authorization

No authorization required

### HTTP request headers

- **Content-Type**: `application/json`
- **Accept**: `application/json`, `application/problem+json`


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
| **409** | Project already linked or idempotency key conflict |  -  |
| **412** | Revision mismatch |  -  |
| **200** | Action updated |  * ETag -  <br>  |
| **400** | Invalid input or state transition |  -  |
| **403** | Permission denied |  -  |
| **404** | Resource not found or owned by another actor |  -  |
| **428** | If-Match required |  -  |

[[Back to top]](#actionresourceapi) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)


## apiV1ActionsIdProjectLinksPost

> apiV1ActionsIdProjectLinksPost(id, idempotencyKey, ifMatch, actionProjectLinkRequest)

Add Link

### Example

```ts
import {
  Configuration,
  ActionResourceApi,
} from '';
import type { ApiV1ActionsIdProjectLinksPostRequest } from '';

async function example() {
  console.log("🚀 Testing  SDK...");
  const api = new ActionResourceApi();

  const body = {
    // string
    id: 38400000-8cf0-11bd-b23e-10b96e4ef00d,
    // string
    idempotencyKey: idempotencyKey_example,
    // string
    ifMatch: ifMatch_example,
    // ActionProjectLinkRequest
    actionProjectLinkRequest: ...,
  } satisfies ApiV1ActionsIdProjectLinksPostRequest;

  try {
    const data = await api.apiV1ActionsIdProjectLinksPost(body);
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
| **actionProjectLinkRequest** | [ActionProjectLinkRequest](ActionProjectLinkRequest.md) |  | |

### Return type

`void` (Empty response body)

### Authorization

No authorization required

### HTTP request headers

- **Content-Type**: `application/json`
- **Accept**: `application/problem+json`


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
| **409** | Project already primary or linked, or idempotency key conflict |  -  |
| **412** | Revision mismatch |  -  |
| **204** | Project link added |  * ETag -  <br>  |
| **400** | Invalid input or state transition |  -  |
| **403** | Permission denied |  -  |
| **404** | Resource not found or owned by another actor |  -  |
| **428** | If-Match required |  -  |

[[Back to top]](#actionresourceapi) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)


## apiV1ActionsIdProjectLinksProjectIdDelete

> apiV1ActionsIdProjectLinksProjectIdDelete(id, projectId, idempotencyKey, ifMatch)

Remove Link

### Example

```ts
import {
  Configuration,
  ActionResourceApi,
} from '';
import type { ApiV1ActionsIdProjectLinksProjectIdDeleteRequest } from '';

async function example() {
  console.log("🚀 Testing  SDK...");
  const api = new ActionResourceApi();

  const body = {
    // string
    id: 38400000-8cf0-11bd-b23e-10b96e4ef00d,
    // string
    projectId: 38400000-8cf0-11bd-b23e-10b96e4ef00d,
    // string
    idempotencyKey: idempotencyKey_example,
    // string
    ifMatch: ifMatch_example,
  } satisfies ApiV1ActionsIdProjectLinksProjectIdDeleteRequest;

  try {
    const data = await api.apiV1ActionsIdProjectLinksProjectIdDelete(body);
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
| **projectId** | `string` |  | [Defaults to `undefined`] |
| **idempotencyKey** | `string` |  | [Defaults to `undefined`] |
| **ifMatch** | `string` |  | [Defaults to `undefined`] |

### Return type

`void` (Empty response body)

### Authorization

No authorization required

### HTTP request headers

- **Content-Type**: Not defined
- **Accept**: `application/problem+json`


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
| **412** | Revision mismatch |  -  |
| **204** | Project link removed |  * ETag -  <br>  |
| **400** | Invalid input or state transition |  -  |
| **403** | Permission denied |  -  |
| **404** | Resource not found or owned by another actor |  -  |
| **409** | Idempotency key conflict |  -  |
| **428** | If-Match required |  -  |

[[Back to top]](#actionresourceapi) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)


## apiV1ActionsPost

> ActionDTO apiV1ActionsPost(idempotencyKey, actionCreateRequest)

Create

### Example

```ts
import {
  Configuration,
  ActionResourceApi,
} from '';
import type { ApiV1ActionsPostRequest } from '';

async function example() {
  console.log("🚀 Testing  SDK...");
  const api = new ActionResourceApi();

  const body = {
    // string
    idempotencyKey: idempotencyKey_example,
    // ActionCreateRequest
    actionCreateRequest: ...,
  } satisfies ApiV1ActionsPostRequest;

  try {
    const data = await api.apiV1ActionsPost(body);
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
| **actionCreateRequest** | [ActionCreateRequest](ActionCreateRequest.md) |  | |

### Return type

[**ActionDTO**](ActionDTO.md)

### Authorization

No authorization required

### HTTP request headers

- **Content-Type**: `application/json`
- **Accept**: `application/json`, `application/problem+json`


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
| **201** | Action created |  * ETag -  <br>  * Location -  <br>  |
| **400** | Invalid input or state transition |  -  |
| **403** | Permission denied |  -  |
| **404** | Resource not found or owned by another actor |  -  |
| **409** | Idempotency key conflict |  -  |

[[Back to top]](#actionresourceapi) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
