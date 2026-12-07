
import httpx


OPENAPI_URL = "http://127.0.0.1:8000/openapi.json"


def fetch_openapi_spec():
    response = httpx.get(OPENAPI_URL, timeout=5.0)
    response.raise_for_status()
    return response.json()


def resolve_schema(spec, schema):
    """Resolve a local OpenAPI schema reference."""

    reference = schema.get("$ref")

    if not reference:
        return schema

    if not reference.startswith("#/"):
        return schema

    parts = [
    part.replace("~1", "/").replace("~0", "~")
    for part in reference[2:].split("/")
]

    resolved = spec

    for part in parts:
        resolved = resolved[part]

    return resolved
def extract_schema_type(schema):

    if "type" in schema:
        return schema["type"]

    if "anyOf" in schema:
        types = [
            item["type"]
            for item in schema["anyOf"]
            if "type" in item and item["type"] != "null"
        ]

        if len(types) == 1:
            return types[0]

    return "unknown"

def extract_endpoints(spec):

    endpoints = []

    paths = spec.get("paths", {})

    for path, path_item in paths.items():

        for method, operation in path_item.items():

            # Ignore non-HTTP metadata entries
            if method.lower() not in {
                "get", "post", "put", "patch", "delete",
                "options", "head", "trace"
            }:
                continue

            endpoint = {
                "path": path,
                "method": method.upper(),
                "summary": operation.get("summary", "No summary"),
                "parameters": [],
                "request_body": [],
                "responses": []
            }

            # Extract parameters
            for parameter in operation.get("parameters", []):

                parameter_info = {
                    "name": parameter["name"],
                    "location": parameter["in"],
                    "required": parameter.get("required", False),
                    "type": extract_schema_type(parameter.get("schema", {}))
                }

                endpoint["parameters"].append(parameter_info)

            # Extract request body
            request_body = operation.get("requestBody", {})
            content = request_body.get("content", {})
            json_content = content.get("application/json", {})
            schema = json_content.get("schema", {})
            schema = resolve_schema(spec, schema)

            properties = schema.get("properties", {})
            required_fields = schema.get("required", [])

            for field_name, field_info in properties.items():

                field = {
                    "name": field_name,
                    "type": field_info.get("type", "unknown"),
                    "required": field_name in required_fields
                }

                endpoint["request_body"].append(field)

            # Extract responses
            responses = operation.get("responses", {})

            for status_code, response_info in responses.items():

                response = {
                    "status_code": status_code,
                    "description": response_info.get(
                        "description", "No description"
                    )
                }

                endpoint["responses"].append(response)

            endpoints.append(endpoint)

    return endpoints


if __name__ == "__main__":

    spec = fetch_openapi_spec()
    endpoints = extract_endpoints(spec)

    print("\nSentinelAPI - Discovered Endpoints")
    print("----------------------------------")

    for endpoint in endpoints:

        print(f"\n{endpoint['method']} {endpoint['path']}")
        print(f"Summary: {endpoint['summary']}")

        for parameter in endpoint["parameters"]:
            print(f"  Parameter: {parameter['name']}")
            print(f"  Location:  {parameter['location']}")
            print(f"  Required:  {parameter['required']}")
            print(f"  Type:      {parameter['type']}")

        for field in endpoint["request_body"]:
            print(f"  Body field: {field['name']}")
            print(f"  Type:       {field['type']}")
            print(f"  Required:   {field['required']}")

        for response in endpoint["responses"]:
            print(f"  Response: {response['status_code']}")
            print(f"  Description: {response['description']}")