import httpx
import asyncio

# Define the endpoint and request payload
API_URL = "http://localhost:80/stream-chat"  # Update with the correct URL
request_payload = {
    "messages": [{"type": "user", "content": "What is the capital of France?"}]
}

async def test_streaming_endpoint():
    async with httpx.AsyncClient() as client:
        try:
            # Make a POST request to the streaming endpoint
            async with client.stream("POST", API_URL, json=request_payload) as response:
                # Check the response status
                if response.status_code != 200:
                    print(f"Error: Received status code {response.status_code}")
                    return
                
                # Read and process the response as it's streamed
                async for line in response.aiter_lines():
                    if line:  # Skip empty lines
                        print(line)  # Print each line of the streamed response as it arrives
            
        except Exception as e:
            print(f"An error occurred: {e}")

# Run the test
if __name__ == "__main__":
    asyncio.run(test_streaming_endpoint())
