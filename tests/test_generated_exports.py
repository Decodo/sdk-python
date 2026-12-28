from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock

import pydantic
import pytest

import decodo
from decodo.api.web_scraping_api import WebScrapingApi
from decodo.codegen.web_scraping_api.generate_targets import _get_targets_file_contents


class TestGeneratedTargetsAll:
    def test_all_lists_every_generated_class_and_union(self, minimal_ir: dict[str, Any]) -> None:
        namespace: dict[str, Any] = {}
        exec(_get_targets_file_contents(minimal_ir["apis"]["webScrapingApi"]), namespace)

        assert namespace["__all__"] == [
            "GoogleSearchParams",
            "GoogleSearchBatchParams",
            "ScrapeRequest",
            "BatchRequest",
            "target_meta",
        ]
        for name in namespace["__all__"]:
            assert name in namespace

    def test_target_meta_marks_only_the_targets_the_ir_flags_as_async_only(self, minimal_ir: dict[str, Any]) -> None:
        api = minimal_ir["apis"]["webScrapingApi"]
        api["targets"]["chatgpt"] = {
            "group": "AI Tools",
            "response_format": "json",
            "async_only": True,
            "parameter_schema": {
                "type": "object",
                "properties": {"target": {"const": "chatgpt"}, "prompt": {"type": "string"}},
                "required": ["target"],
                "additionalProperties": False,
            },
        }
        namespace: dict[str, Any] = {}
        exec(_get_targets_file_contents(api), namespace)

        assert namespace["target_meta"]["chatgpt"] == {
            "group": "AI Tools",
            "response_format": "json",
            "async_only": True,
            "parameters": ["prompt"],
        }
        assert "async_only" not in namespace["target_meta"]["google_search"]

    def test_batch_params_take_a_list_of_prompts_and_keep_other_fields_single(
        self, minimal_ir: dict[str, Any]
    ) -> None:
        api = minimal_ir["apis"]["webScrapingApi"]
        api["targets"]["chatgpt"] = {
            "group": "AI Tools",
            "response_format": "json",
            "parameter_schema": {
                "type": "object",
                "properties": {
                    "target": {"const": "chatgpt"},
                    "prompt": {"type": "string"},
                    "geo": {"type": "string"},
                    "parse": {"type": "boolean"},
                },
                "required": ["target"],
                "additionalProperties": False,
            },
        }
        namespace: dict[str, Any] = {}
        exec(_get_targets_file_contents(api), namespace)
        for name in ("ChatgptParams", "ChatgptBatchParams", "GoogleSearchBatchParams"):
            namespace[name].model_rebuild(_types_namespace=namespace)
        prompts = ["What is the capital of Lithuania?", "Who wrote Dune?"]

        batch = namespace["ChatgptBatchParams"](prompt=prompts, geo="United States", parse=True)
        http = MagicMock()
        http.post.return_value = {"queries": []}
        WebScrapingApi(http).scrape_batch(batch)

        http.post.assert_called_once_with(
            "/v3/task/batch",
            {"target": "chatgpt", "prompt": prompts, "geo": "United States", "parse": True},
        )
        assert namespace["GoogleSearchBatchParams"](query=["coffee", "tea"]).query == ["coffee", "tea"]
        with pytest.raises(pydantic.ValidationError):
            namespace["ChatgptBatchParams"](prompt="one prompt")
        with pytest.raises(pydantic.ValidationError):
            namespace["ChatgptBatchParams"](prompt=prompts, geo=["United States"])
        with pytest.raises(pydantic.ValidationError):
            namespace["ChatgptParams"](prompt=prompts)


@pytest.mark.skipif(not decodo._codegen_available, reason="generated types not present")
class TestPackageExports:
    def test_every_generated_name_is_importable_from_decodo(self) -> None:
        from decodo.generated import parameters, targets

        for name in targets.__all__:
            assert getattr(decodo, name) is getattr(targets, name)
            assert name in decodo.__all__
        for name in ["ParameterMeta", "parameter_meta"]:
            assert getattr(decodo, name) is getattr(parameters, name)
            assert name in decodo.__all__

    def test_target_absent_from_ir_raises_attribute_error(self) -> None:
        with pytest.raises(AttributeError):
            decodo.NoSuchTargetParams  # noqa: B018
