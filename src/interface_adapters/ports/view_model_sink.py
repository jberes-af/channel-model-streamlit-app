# src/interface_adapters/ports/view_model_sink.py

from typing import Protocol, TypeVar

ViewModelT = TypeVar("ViewModelT", contravariant=True)


class ViewModelSink(Protocol[ViewModelT]):
    def set(self, view_model: ViewModelT) -> None:
        ...