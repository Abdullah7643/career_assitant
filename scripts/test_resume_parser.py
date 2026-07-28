from app.parsers.llm_resume_parser import  parse_resume_with_focused_extractors
from app.parsers.pdf_parser import extract_text_from_pdf


file_path = "storage/resumes/63aedc01-bc55-4dcb-be06-07cb43d3b9ef_12202337.pdf"

resume_text = extract_text_from_pdf(file_path)


skills_result = parse_resume_with_focused_extractors(resume_text)

print(skills_result.model_dump_json(indent=2))