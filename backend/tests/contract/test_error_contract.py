from api.errors import ErrorCode, error_response


def test_error_response_shape() -> None:
    response = error_response(ErrorCode.VALIDATION_ERROR, "Flow definition is invalid")
    assert response == {
        "error": {
            "code": "VALIDATION_ERROR",
            "message": "Flow definition is invalid",
            "details": {},
        }
    }
