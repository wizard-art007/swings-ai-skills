"""Synthesize pipeline step sequences into BPMN 2.0 XML workflow diagrams."""

import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Union

from vendor.agents365_ai_drawio_skill.bpmn_generator import generate_bpmn
from vendor.agents365_ai_drawio_skill.diagram_helper import sanitize_id


def generate_custom_bpmn_xml(steps: List[str]) -> str:
    """Generate valid BPMN 2.0 XML for a sequence of step names."""
    ET.register_namespace("bpmn", "http://www.omg.org/spec/BPMN/20100524/MODEL")
    ET.register_namespace("bpmndi", "http://www.omg.org/spec/BPMN/20100524/DI")
    ET.register_namespace("dc", "http://www.omg.org/spec/DD/20100524/DC")
    ET.register_namespace("di", "http://www.omg.org/spec/DD/20100524/DI")

    bpmn_ns = "http://www.omg.org/spec/BPMN/20100524/MODEL"

    definitions = ET.Element(
        f"{{{bpmn_ns}}}definitions",
        attrib={
            "id": "Definitions_1",
            "targetNamespace": "http://bpmn.io/schema/bpmn",
        },
    )

    process = ET.SubElement(
        definitions,
        f"{{{bpmn_ns}}}process",
        attrib={
            "id": "Process_1",
            "isExecutable": "false",
        },
    )

    ET.SubElement(
        process,
        f"{{{bpmn_ns}}}startEvent",
        attrib={
            "id": "StartEvent_1",
            "name": "Start",
        },
    )

    prev_id = "StartEvent_1"

    for idx, step_name in enumerate(steps, start=1):
        clean_name = str(step_name).strip()
        safe_name = sanitize_id(clean_name) if clean_name else f"step_{idx}"
        activity_id = f"Activity_{idx}_{safe_name}"
        flow_id = f"Flow_{prev_id}_to_{activity_id}"

        ET.SubElement(
            process,
            f"{{{bpmn_ns}}}sequenceFlow",
            attrib={
                "id": flow_id,
                "sourceRef": prev_id,
                "targetRef": activity_id,
            },
        )

        ET.SubElement(
            process,
            f"{{{bpmn_ns}}}task",
            attrib={
                "id": activity_id,
                "name": clean_name,
            },
        )

        prev_id = activity_id

    final_flow_id = f"Flow_{prev_id}_to_EndEvent_1"
    ET.SubElement(
        process,
        f"{{{bpmn_ns}}}sequenceFlow",
        attrib={
            "id": final_flow_id,
            "sourceRef": prev_id,
            "targetRef": "EndEvent_1",
        },
    )

    ET.SubElement(
        process,
        f"{{{bpmn_ns}}}endEvent",
        attrib={
            "id": "EndEvent_1",
            "name": "End",
        },
    )

    return ET.tostring(definitions, encoding="utf-8", xml_declaration=True).decode("utf-8")


def build_pipeline_bpmn(steps: List[Union[str, Dict[str, Any]]]) -> str:
    """Build BPMN 2.0 XML representation for a pipeline step list."""
    parsed_steps: List[str] = []
    if isinstance(steps, list):
        for s in steps:
            if isinstance(s, str):
                parsed_steps.append(s)
            elif isinstance(s, dict):
                val = s.get("name") or s.get("step") or s.get("description") or str(s)
                parsed_steps.append(str(val))
            else:
                parsed_steps.append(str(s))

    if parsed_steps:
        try:
            desc = "\n".join(f"{i+1}. {step}" for i, step in enumerate(parsed_steps))
            vendor_xml = generate_bpmn(desc)
            if vendor_xml and "<" in vendor_xml and "process" in vendor_xml.lower():
                if any(step in vendor_xml for step in parsed_steps):
                    ET.fromstring(vendor_xml)
                    return vendor_xml
        except Exception:
            pass

    return generate_custom_bpmn_xml(parsed_steps)
