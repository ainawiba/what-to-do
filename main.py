import os,csv
from datetime import date
from flask import Flask, render_template, request, url_for, flash
from werkzeug.utils import redirect, secure_filename

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ['FLASK_SECRET_KEY']

today = date.today().strftime("%Y-%m-%d")
directory = os.path.join(app.static_folder, "files")

@app.route('/',methods=['GET','POST'])
def home():
    default_title = f"New_note_{today}"
    if request.method == 'POST':
        tasks = request.form.getlist('tasks[]')
        if tasks:
            filename = request.form.get('title') or default_title
            with open(f'static/files/{filename}.csv', newline='', encoding='utf-8', mode='a') as csv_file:
                writer = csv.writer(csv_file)
                for task in tasks:
                    writer.writerow([task])
            flash("You new list has been successfully created")
        return redirect(url_for('home'))

    return render_template('index.html',title=default_title)

@app.route("/lists")
def show_lists():
    files = os.listdir("static/files")
    return render_template("lists.html",files=files)

@app.route("/edit/<filename>", methods=['POST','GET'])
def edit_list(filename):
    filename = secure_filename(filename)
    path = os.path.join(directory, filename)
    with open(path,"r",encoding="utf-8") as file:
        lines = file.read().splitlines()

    if request.method == 'POST':
        new_lines = request.form.getlist('lines[]')
        with open(f'static/files/{filename}', newline='', encoding='utf-8', mode='w') as csv_file:
            writer = csv.writer(csv_file)
            for line in new_lines:
                writer.writerow([line])
        flash("You to-do list has been successfully updated")
        return redirect(url_for('edit_list', filename=filename))
    return render_template("edit.html",lines=lines,filename=filename)

@app.route("/d/<filename>",methods=['POST'])
def delete_file(filename):
    filename = secure_filename(filename)
    path = os.path.join(directory, filename)
    if os.path.exists(path):
        os.remove(path)

    return redirect(url_for('show_lists'))

if __name__ == "__main__":
    app.run(debug=True)