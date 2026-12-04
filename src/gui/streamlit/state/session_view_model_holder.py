# src/gui/streamlit/state/session_view_model_holder.py

import streamlit as st
from typing import Generic, TypeVar

ViewModelT = TypeVar("ViewModelT")


class SessionViewModelHolder(Generic[ViewModelT]):
    def __init__(self, key: str) -> None:
        self._key = key

    @property
    def key(self) -> str:
        return self._key

    def set(self, view_model: ViewModelT) -> None:
        st.session_state[self._key] = view_model

    def get(self) -> ViewModelT | None:
        return st.session_state.get(self._key)

    def clear(self) -> None:
        st.session_state.pop(self._key, None)
