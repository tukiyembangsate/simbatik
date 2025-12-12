from app import create_app, db
from app.models.program import Program

app = create_app()

def update_objectives_html():
    with app.app_context():
        program = Program.query.first()
        if program and program.objectives:
            # Convert newline separated text to HTML list
            lines = [line.strip() for line in program.objectives.split('\n') if line.strip()]
            html_list = "<ul>" + "".join([f"<li>{line}</li>" for line in lines]) + "</ul>"
            program.objectives = html_list
            db.session.commit()
            print("Updated objectives to HTML format.")

if __name__ == "__main__":
    update_objectives_html()
