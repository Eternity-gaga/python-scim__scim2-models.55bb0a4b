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
        types = get_args(resource_union)
        if not types:
            return resource_union

        tagged = []
        for t in types:
            origin = get_origin(t) or t
            if hasattr(origin, '__annotations__') and 'schemas' in origin.__annotations__:
                schema = origin.__annotations__['schemas']
                if isinstance(schema, list) and len(schema) > 0:
                    tag = Tag(schema[0])
                    tagged.append(Annotated[t, tag])
        
        if not tagged:
            return resource_union
            
        return Union[tuple(tagged)] if len(tagged) > 1 else tagged[0]

    def __new__(cls, name, bases, attrs, **kwargs):
        # Get the generic type parameter (AnyResource)
        generic_bases = [b for b in bases if hasattr(b, '__parameters__')]
        if generic_bases:
            type_param = generic_bases[0].__parameters__[0]
            
            # Process the resources field if it exists
            if 'resources' in attrs and hasattr(attrs['resources'], 'annotation'):
                resource_union = attrs['resources'].annotation.__args__[0]
                if get_origin(resource_union) is Union:
                    attrs['resources'].annotation = List[cls.tagged_resource_union(resource_union)]
        
        return super().__new__(cls, name, bases, attrs, **kwargs)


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
