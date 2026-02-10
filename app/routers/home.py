from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Render the home page with all available tools."""
    return templates.TemplateResponse("home.html", {"request": request})


@router.get("/about", response_class=HTMLResponse)
async def about(request: Request):
    """Render the about page."""
    return templates.TemplateResponse("base.html", {
        "request": request,
        "title": "About",
        "content": """
        <div class="container">
            <h1>About PDF Suite</h1>
            <p>PDF Suite is a comprehensive PDF manipulation tool that allows you to:</p>
            <ul>
                <li>Merge multiple PDFs into one</li>
                <li>Split PDFs into separate pages</li>
                <li>Compress PDFs to reduce file size</li>
                <li>Convert PDFs to images and vice versa</li>
                <li>Rotate PDF pages</li>
                <li>Extract text from PDFs</li>
                <li>Protect PDFs with passwords</li>
            </ul>
            <p>All processing is done locally on the server to ensure your privacy.</p>
        </div>
        """
    })