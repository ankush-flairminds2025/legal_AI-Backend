# wadia-ghandy-backend

To run this code, the command is: uvicorn app:app --reload
To run with async capabilities : uvicorn app:app --workers 4

To check for APIs in Postman, go to Body tab and in it click on raw option in JSON format and payload will be:

{
  "domain": "domain-name",
  "sub_domain": "sub_domain-name",
  "prompt": "This prompt will be ignored.",
}

To test summarize_file API use swagger UI to upload the file and test for the API.