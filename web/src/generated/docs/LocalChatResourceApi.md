# LocalChatResourceApi

All URIs are relative to *http://localhost:8080*

| Method | HTTP request | Description |
|------------- | ------------- | -------------|
| [**sendLocalChat**](LocalChatResourceApi.md#sendlocalchat) | **POST** /api/v1/local-chat | Send |



## sendLocalChat

> LocalChatReply sendLocalChat(localChatRequest)

Send

### Example

```ts
import {
  Configuration,
  LocalChatResourceApi,
} from '';
import type { SendLocalChatRequest } from '';

async function example() {
  console.log("🚀 Testing  SDK...");
  const api = new LocalChatResourceApi();

  const body = {
    // LocalChatRequest
    localChatRequest: ...,
  } satisfies SendLocalChatRequest;

  try {
    const data = await api.sendLocalChat(body);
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
| **localChatRequest** | [LocalChatRequest](LocalChatRequest.md) |  | |

### Return type

[**LocalChatReply**](LocalChatReply.md)

### Authorization

No authorization required

### HTTP request headers

- **Content-Type**: `application/json`
- **Accept**: `application/json`


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
| **200** | Local model reply |  -  |
| **400** | Expected a nonblank message of at most 4096 characters |  -  |
| **403** | Local chat permission denied |  -  |
| **503** | Local chat disabled, unavailable or timed out |  -  |

[[Back to top]](#localchatresourceapi) [[Back to API list]](../README.md#api-endpoints) [[Back to Model list]](../README.md#models) [[Back to README]](../README.md)
