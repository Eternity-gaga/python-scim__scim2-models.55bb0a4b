from typing import Annotated
from typing import Optional

from pydantic import PlainSerializer

from ..base import Required
from ..utils import int_to_str
from .message import Message


class Error(Message):
    """Representation of SCIM API errors."""
    schemas: Annotated[list[str], Required.true] = [
        'urn:ietf:params:scim:api:messages:2.0:Error']
    status: Annotated[Optional[int], PlainSerializer(int_to_str)] = None
    """The HTTP status code (see Section 6 of [RFC7231]) expressed as a JSON
    string."""
    scim_type: Optional[str] = None
    """A SCIM detail error keyword."""
    detail: Optional[str] = None
    """A detailed human-readable message."""

    @classmethod
    def make_invalid_filter_error(cls):
        """Pre-defined error intended to be raised when the specified filter syntax was invalid (does not comply with :rfc:`Figure 1 of RFC7644 <7644#section-3.4.2.2>`), or the specified attribute and filter comparison combination is not supported."""
        error = cls()
        error.status = 400
        error.scim_type = "invalidFilter"
        error.detail = "The specified filter syntax was invalid"
        return error

    @classmethod
    def make_too_many_error(cls):
        """Pre-defined error intended to be raised when the specified filter yields many more results than the server is willing to calculate or process.  For example, a filter such as ``(userName pr)`` by itself would return all entries with a ``userName`` and MAY not be acceptable to the service provider."""
        error = cls()
        error.status = 400
        error.scim_type = "tooMany"
        error.detail = "The specified filter yields too many results"
        return error

    @classmethod
    def make_uniqueness_error(cls):
        """Pre-defined error intended to be raised when One or more of the attribute values are already in use or are reserved."""
        error = cls()
        error.status = 400
        error.scim_type = "uniqueness"
        error.detail = "One or more attribute values are already in use or reserved"
        return error

    @classmethod
    def make_mutability_error(cls):
        """Pre-defined error intended to be raised when the attempted modification is not compatible with the target attribute's mutability or current state (e.g., modification of an "immutable" attribute with an existing value)."""
        error = cls()
        error.status = 400
        error.scim_type = "mutability"
        error.detail = "The attempted modification is not compatible with the target attribute's mutability"
        return error

    @classmethod
    def make_invalid_syntax_error(cls):
        """Pre-defined error intended to be raised when the request body message structure was invalid or did not conform to the request schema."""
        error = cls()
        error.status = 400
        error.scim_type = "invalidSyntax"
        error.detail = "The request body message structure was invalid"
        return error

    @classmethod
    def make_invalid_path_error(cls):
        """Pre-defined error intended to be raised when the "path" attribute was invalid or malformed (see :rfc:`Figure 7 of RFC7644 <7644#section-3.5.2>`)."""
        error = cls()
        error.status = 400
        error.scim_type = "invalidPath"
        error.detail = "The 'path' attribute was invalid or malformed"
        return error

    @classmethod
    def make_no_target_error(cls):
        """Pre-defined error intended to be raised when the specified "path" did not yield an attribute or attribute value that could be operated on.  This occurs when the specified "path" value contains a filter that yields no match."""
        error = cls()
        error.status = 400
        error.scim_type = "noTarget"
        error.detail = "The specified 'path' did not yield an attribute or attribute value"
        return error

    @classmethod
    def make_invalid_value_error(cls):
        """Pre-defined error intended to be raised when a required value was missing, or the value specified was not compatible with the operation or attribute type (see :rfc:`Section 2.2 of RFC7643 <7643#section-2.2>`), or resource schema (see :rfc:`Section 4 of RFC7643 <7643#section-4>`)."""
        error = cls()
        error.status = 400
        error.scim_type = "invalidValue"
        error.detail = "A required value was missing or invalid"
        return error

    @classmethod
    def make_invalid_version_error(cls):
        """Pre-defined error intended to be raised when the specified SCIM protocol version is not supported (see :rfc:`Section 3.13 of RFC7644 <7644#section-3.13>`)."""
        error = cls()
        error.status = 400
        error.scim_type = "invalidVers"
        error.detail = "The specified SCIM protocol version is not supported"
        return error

    @classmethod
    def make_sensitive_error(cls):
        """Pre-defined error intended to be raised when the specified request cannot be completed, due to the passing of sensitive (e.g., personal) information in a request URI.  For example, personal information SHALL NOT be transmitted over request URIs.  See :rfc:`Section 7.5.2 of RFC7644 <7644#section-7.5.2>`."""
        error = cls()
        error.status = 400
        error.scim_type = "sensitive"
        error.detail = "The request contains sensitive information in the URI"
        return error
