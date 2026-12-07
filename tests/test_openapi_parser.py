from scanner.openapi_parser import fetch_openapi_spec, extract_endpoints


def test_endpoint_discovery():

    spec = fetch_openapi_spec()
    endpoints = extract_endpoints(spec)

    discovered_paths = {
        endpoint["path"]
        for endpoint in endpoints
    }

    expected_paths = {
        "/",
        "/vulnerable/accounts/{account_id}",
        "/secure/accounts/{account_id}",
        "/accounts"
    }

    assert discovered_paths == expected_paths
def test_http_methods():

    spec = fetch_openapi_spec()
    endpoints = extract_endpoints(spec)

    endpoint_methods = {
        (endpoint["path"], endpoint["method"])
        for endpoint in endpoints
    }

    assert ("/", "GET") in endpoint_methods
    assert ("/vulnerable/accounts/{account_id}", "GET") in endpoint_methods
    assert ("/secure/accounts/{account_id}", "GET") in endpoint_methods
    assert ("/accounts", "POST") in endpoint_methods
def test_parameter_extraction():

    spec = fetch_openapi_spec()
    endpoints = extract_endpoints(spec)

    secure_endpoint = next(
        endpoint
        for endpoint in endpoints
        if endpoint["path"] == "/secure/accounts/{account_id}"
    )

    parameters = secure_endpoint["parameters"]
    print("\nExtracted parameters:", parameters)
    account_id = next(
        parameter
        for parameter in parameters
        if parameter["name"] == "account_id"
    )

    authorization = next(
        parameter
        for parameter in parameters
        if parameter["name"] == "authorization"
    )

    assert account_id["location"] == "path"
    assert account_id["required"] is True
    assert account_id["type"] == "integer"

    assert authorization["location"] == "header"
    assert authorization["required"] is False

def test_request_body_extraction():

    spec = fetch_openapi_spec()
    endpoints = extract_endpoints(spec)

    create_endpoint = next(
        endpoint
        for endpoint in endpoints
        if endpoint["path"] == "/accounts"
    )

    body_fields = create_endpoint["request_body"]

    expected_fields = {
        "account_id": ("integer", True),
        "owner": ("string", True),
        "balance": ("integer", True)
    }

    extracted_fields = {
        field["name"]: (field["type"], field["required"])
        for field in body_fields
    }

    assert extracted_fields == expected_fields

def test_response_extraction():

    spec = fetch_openapi_spec()
    endpoints = extract_endpoints(spec)

    secure_endpoint = next(
        endpoint
        for endpoint in endpoints
        if endpoint["path"] == "/secure/accounts/{account_id}"
    )

    response_codes = {
        response["status_code"]
        for response in secure_endpoint["responses"]
    }

    assert "200" in response_codes
    assert "422" in response_codes
def test_parameter_types():

    spec = fetch_openapi_spec()
    endpoints = extract_endpoints(spec)

    secure_endpoint = next(
        endpoint
        for endpoint in endpoints
        if endpoint["path"] == "/secure/accounts/{account_id}"
    )

    parameter_types = {
        parameter["name"]: parameter["type"]
        for parameter in secure_endpoint["parameters"]
    }

    assert parameter_types["account_id"] == "integer"
    assert parameter_types["authorization"] == "string"

def test_schema_reference_resolution():

    from scanner.openapi_parser import resolve_schema

    spec = {
        "components": {
            "schemas": {
                "Account": {
                    "type": "object",
                    "properties": {
                        "account_id": {
                            "type": "integer"
                        }
                    }
                }
            }
        }
    }

    schema = {
        "$ref": "#/components/schemas/Account"
    }

    resolved = resolve_schema(spec, schema)

    assert resolved["type"] == "object"
    assert "account_id" in resolved["properties"]
    assert resolved["properties"]["account_id"]["type"] == "integer"

def test_escaped_schema_reference_resolution():

    from scanner.openapi_parser import resolve_schema

    spec = {
        "components": {
            "schemas": {
                "Billing/Address": {
                    "type": "object",
                    "properties": {
                        "postal_code": {
                            "type": "string"
                        }
                    }
                }
            }
        }
    }

    schema = {
        "$ref": "#/components/schemas/Billing~1Address"
    }

    resolved = resolve_schema(spec, schema)

    assert resolved["type"] == "object"
    assert "postal_code" in resolved["properties"]
