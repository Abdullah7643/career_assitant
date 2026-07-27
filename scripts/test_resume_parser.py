from app.parsers.llm_resume_parser import  parse_resume_with_focused_extractors
from app.parsers.pdf_parser import extract_text_from_pdf


file_path = "storage/resumes/11187796.pdf"

resume_text = extract_text_from_pdf(file_path)


skills_result = parse_resume_with_focused_extractors(resume_text)

print(skills_result.model_dump_json(indent=2))