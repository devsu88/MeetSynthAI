```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	input_validation_node(input_validation_node)
	speech_to_text_node(speech_to_text_node)
	unified_extraction_node(unified_extraction_node)
	markdown_report_generator_node(markdown_report_generator_node)
	report_evaluation_node(report_evaluation_node)
	__end__([<p>__end__</p>]):::last
	__start__ --> input_validation_node;
	input_validation_node -. &nbsp;end&nbsp; .-> __end__;
	input_validation_node -.-> speech_to_text_node;
	input_validation_node -.-> unified_extraction_node;
	markdown_report_generator_node --> report_evaluation_node;
	report_evaluation_node -. &nbsp;end&nbsp; .-> __end__;
	report_evaluation_node -. &nbsp;retry&nbsp; .-> unified_extraction_node;
	speech_to_text_node --> unified_extraction_node;
	unified_extraction_node -. &nbsp;end&nbsp; .-> __end__;
	unified_extraction_node -. &nbsp;continue&nbsp; .-> markdown_report_generator_node;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc

```