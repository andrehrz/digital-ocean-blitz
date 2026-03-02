# Image Thumbnail Creator

## Supported api endpoints
### `POST /images`

Endpoint used to submit a photo into the application

Expects: File input in JPEG format. Must provide a preset query parameter: Options are `small, medium, large, or custom`. If custom preset is selected, must provide `custom_width and custom_height` query parameters as well

curl -X POST "http://{hostip}:8080/images?preset=MEDIUM" -F "file=@image.jpg"

### `GET /images/{id}`
Will need to provide image id uuid in request url, and outputs image metadata 

curl -X GET "http://{hostip}:8080/images/some-uid


### `GET /images/[id]/file`
Endpoint to request image thumbnail file download

curl -X GET "http://{hostip}:8080/images/some-uid/file

## run locally
`uvicorn main:app --reload`
