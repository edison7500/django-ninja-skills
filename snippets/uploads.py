"""Report the size and SHA-256 of a multipart upload.

Mount this router with `api.add_router("/uploads/", router)` and expose
`path("api/", api.urls)` in the Django URLconf.

For multipart PUT or PATCH, add
`ninja.compatibility.files.fix_request_files_middleware` to Django's MIDDLEWARE.
Test those methods through the Django test client so requests pass through
that middleware.

The per-file limit is checked after Django parses the request. Use a request
body limit at the ingress when uploads must be rejected before parsing.
Validate file contents before using a claimed format or MIME type.
"""

from hashlib import sha256

from ninja import Body, Field, File, Form, Router, Schema, Status, UploadedFile

MAX_ATTACHMENT_BYTES = 5 * 1024 * 1024

router = Router(tags=["Uploads"])


class UploadForm(Schema):
    label: str = Field(min_length=1, max_length=100)


class UploadMetadata(UploadForm):
    tags: list[str] = Field(max_length=10)


class UploadInspection(Schema):
    label: str
    tags: list[str]
    size_bytes: int
    sha256: str


class UploadError(Schema):
    detail: str


def _inspect_attachment(
    attachment: UploadedFile, label: str, tags: list[str]
) -> UploadInspection | Status[UploadError]:
    if attachment.size > MAX_ATTACHMENT_BYTES:
        return Status(413, UploadError(detail="Attachment exceeds 5 MiB"))

    digest = sha256()
    for chunk in attachment.chunks():
        digest.update(chunk)

    return UploadInspection(
        label=label,
        tags=tags,
        size_bytes=attachment.size,
        sha256=digest.hexdigest(),
    )


@router.post("/inspect-form", response={200: UploadInspection, 413: UploadError})
def inspect_form(request, form: Form[UploadForm], attachment: File[UploadedFile]):
    """Send `label` and `attachment` as separate multipart fields."""
    return _inspect_attachment(attachment, label=form.label, tags=[])


@router.post("/inspect-json", response={200: UploadInspection, 413: UploadError})
def inspect_json(
    request, metadata: Body[UploadMetadata], attachment: File[UploadedFile]
):
    """Send JSON such as {"label": "daily", "tags": ["csv"]} in the metadata part."""
    return _inspect_attachment(attachment, label=metadata.label, tags=metadata.tags)
