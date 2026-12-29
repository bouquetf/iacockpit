# ModelDraftResourceApi

All URIs are relative to *http://localhost:8080*

| Method | HTTP request | Description |
|------------- | ------------- | -------------|
| [**createModelDraft**](ModelDraftResourceApi.md#createmodeldraft) | **POST** /api/v1/projects/{projectId}/model-drafts | Create |
| [**getModelDraft**](ModelDraftResourceApi.md#getmodeldraft) | **GET** /api/v1/projects/{projectId}/model-drafts/{draftId} | Get |



## createModelDraft

> ModelDraft createModelDraft(projectId, idempotencyKey, modelDraftRequest)

Create

### Example

```ts
import {
  Configuration,
  ModelDraftResourceApi,
} from '';
import type { CreateModelDraftRequest } from '';

async function example() {
  console.log("🚀 Testing  SDK...");
  const api = new ModelDraftResourceApi();

  const body = {
    // string
    projectId: 38400000-8cf0-11bd-b23e-10b96e4ef00d,
    // string
    idempotencyKey: idempotencyKey_example,
    // ModelDraftRequest
    modelDraftRequest: ...,
  } satisfies CreateModelDraftRequest;

  try {
    const data = await api.createModelDraft(body);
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
| **idempotencyKey** | `string` |  | [Defaults to `undefined`] |
| **modelDraftRequest** | [ModelDraftRequest](ModelDraftRequest.md) |  | |

### Return type

[**ModelDraft**](ModelDraft.md)

### Authorization

No authorization required

### HTTP request headers

- **Content-Type**: `application/json`
- **Accept**: `application/json`, `application/problem+json`


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
| **403** | Permission denied |  -  |
| **404** | Project or draft not found in the current scope |  -  |
| **503** | Authorization unavailable |  -  |
| **201** | Draft created |  * ETag -  <br>  * Location -  <br>  |
| **400** | Invalid draft or idempotency key |  -  |
| **409** | Idempotency key conflict |  -  |

[[Back to top]](#modeldraftresourceapi) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)


## getModelDraft

> ModelDraft getModelDraft(draftId, projectId)

Get

### Example

```ts
import {
  Configuration,
  ModelDraftResourceApi,
} from '';
import type { GetModelDraftRequest } from '';

async function example() {
  console.log("🚀 Testing  SDK...");
  const api = new ModelDraftResourceApi();

  const body = {
    // string
    draftId: 38400000-8cf0-11bd-b23e-10b96e4ef00d,
    // string
    projectId: 38400000-8cf0-11bd-b23e-10b96e4ef00d,
  } satisfies GetModelDraftRequest;

  try {
    const data = await api.getModelDraft(body);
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
| **draftId** | `string` |  | [Defaults to `undefined`] |
| **projectId** | `string` |  | [Defaults to `undefined`] |

### Return type

[**ModelDraft**](ModelDraft.md)

### Authorization

No authorization required

### HTTP request headers

- **Content-Type**: Not defined
- **Accept**: `application/json`


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
| **403** | Permission denied |  -  |
| **404** | Project or draft not found in the current scope |  -  |
| **503** | Authorization unavailable |  -  |
| **200** | Draft |  * ETag -  <br>  |

[[Back to top]](#modeldraftresourceapi) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
