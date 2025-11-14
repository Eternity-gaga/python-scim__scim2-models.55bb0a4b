from typing import Annotated
from typing import Any
from typing import Generic
from typing import Optional
from typing import Union
from typing import get_args
from typing import get_origin

from pydantic import Discriminator
from pydantic import Field
from pydantic import Tag
from pydantic import ValidationInfo
from pydantic import ValidatorFunctionWrapHandler
from pydantic import model_validator
from pydantic_core import PydanticCustomError
from typing_extensions import Self

from ..base import BaseModel
from ..base import BaseModelType
from ..base import Context
from ..base import Required
from ..rfc7643.resource import AnyResource
from .message import Message


class ListResponseMetaclass(BaseModelType):
    def tagged_resource_union(resource_union):
        """Build Discriminated Unions, so pydantic can guess which class are needed to instantiate by inspecting a payload.

        https://docs.pydantic.dev/latest/concepts/unions/#discriminated-unions
        """
        if get_origin(resource_union) is Union:
            types = get_args(resource_union)
        else:
            types = (resource_union,)
    
        tagged_types = []
        for t in types:
            if hasattr(t, "__pydantic_model__"):
                model = t.__pydantic_model__
            else:
                model = t
            
            if not hasattr(model, "schemas"):
                continue
            
            schemas = getattr(model, "schemas")
            if not schemas:
                continue
            
            if isinstance(schemas, list):
                schema = schemas[0]
            else:
                schema = schemas
            
            tagged_types.append(Annotated[t, Tag(schema)])
    
        if not tagged_types:
            return resource_union
        
        if len(tagged_types) == 1:
            return tagged_types[0]
        
        return Union[tuple(tagged_types)]

    def __new__(cls, name, bases, attrs, **kwargs):
        if kwargs.get("__pydantic_generic_metadata__") and kwargs[
            "__pydantic_generic_metadata__"
        ].get("args"):
            tagged_union = cls.tagged_resource_union(
                kwargs["__pydantic_generic_metadata__"]["args"][0]
            )
            kwargs["__pydantic_generic_metadata__"]["args"] = (tagged_union,)

        klass = super().__new__(cls, name, bases, attrs, **kwargs)
        return klass


class ListResponse(Message, Generic[AnyResource], metaclass=ListResponseMetaclass):
    schemas: Annotated[list[str], Required.true] = [
        "urn:ietf:params:scim:api:messages:2.0:ListResponse"
    ]

    total_results: Optional[int] = None
    """The total number of results returned by the list or query operation."""

    start_index: Optional[int] = None
    """The 1-based index of the first result in the current set of list
    results."""

    items_per_page: Optional[int] = None
    """The number of resources returned in a list response page."""

    resources: Optional[list[AnyResource]] = Field(
        None, serialization_alias="Resources"
    )
    """A multi-valued list of complex objects containing the requested
    resources."""

    @model_validator(mode="wrap")
    @classmethod
    def check_results_number(
        cls, value: Any, handler: ValidatorFunctionWrapHandler, info: ValidationInfo
    ) -> Self:
        """:rfc:`RFC7644 §3.4.2 <7644#section-3.4.2.4>` indicates that 'resources' must be set if 'totalResults' is non-zero."""
        obj = handler(value)

        if (
            not info.context
            or not info.context.get("scim")
            or not Context.is_response(info.context["scim"])
        ):
            return obj

        if obj.total_results > 0 and not obj.resources:
            raise PydanticCustomError(
                "no_resource_error",
                "Field 'resources' is missing or null but 'total_results' is non-zero.",
            )

        return obj
