from flask import Flask, render_template, request, redirect, url_for
from flask_mail import Mail, Message
from flask_mysqldb import MySQL
from datetime import datetime
import os

app = Flask(__name__)

app.config['MAIL_SERVER'] = 'smtp.gmail.com'  # Адреса SMTP-сервера
app.config['MAIL_PORT'] = 465  # Порт SMTP-сервера (SSL)
app.config['MAIL_USE_TLS'] = False  # Використовувати TLS?
app.config['MAIL_USE_SSL'] = True  # Використовувати SSL?
app.config['MAIL_USERNAME'] = ''  # електронна пошта
app.config['MAIL_PASSWORD'] = ''  # пароль електронної пошти

mail = Mail(app)

app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')
app.config['POST_PHOTOS_FOLDER'] = os.path.join('static', 'post_photos')

# Налаштування для підключення до бази даних MySQL
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_DB'] = 'tez'

mysql = MySQL(app)

# Створюємо папку для зберігання завантажених зображень, якщо її ще немає
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

if not os.path.exists(app.config['POST_PHOTOS_FOLDER']):
    os.makedirs(app.config['POST_PHOTOS_FOLDER'])

@app.route("/")
def main():
    return render_template('main.html')

@app.route("/product")
def product():
    category_id = request.args.get('category')
    cur = mysql.connection.cursor()
    if category_id:
        cur.execute("SELECT * FROM equipment WHERE category_id = %s", (category_id,))
    else:
        cur.execute("SELECT * FROM equipment")
    data = cur.fetchall()
    cur.execute("SELECT * FROM categories")
    categories = cur.fetchall()
    cur.close()
    return render_template('product.html', equipment=data, categories=categories, selected_category=category_id)

@app.route('/product/<int:id>')
def product_detail(id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM equipment WHERE id = %s", (id,))
    equipment = cur.fetchone()
    cur.close()
    return render_template('product_detail.html', equipment=equipment)

@app.route("/blog")
def blog():
    cur = mysql.connection.cursor()
    cur.execute('SELECT id, title, intro, content, photo, created_at FROM posts ORDER BY created_at DESC')
    posts = cur.fetchall()
    cur.close()
    return render_template('blog.html', posts=posts)

@app.route('/post/<int:post_id>')
def post_detail(post_id):
    cur = mysql.connection.cursor()
    cur.execute('SELECT title, intro, content, photo, created_at FROM posts WHERE id = %s', (post_id,))
    post = cur.fetchone()
    cur.close()
    return render_template('post_detail.html', post=post)

@app.route("/about_us")
def about_us():
    return render_template('about_us.html')

@app.route("/contacts")
def contacts():
    return render_template('contacts.html')

@app.route("/add-products", methods=['POST', 'GET'])
def add_equipment():
    if request.method == "POST":
        name = request.form['name']
        description = request.form['description']
        image = request.files['image']
        category_id = request.form['category']

        if image and image.filename != '':
            image_filename = image.filename
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], image_filename)
            image.save(image_path)

            # Вставка даних у базу даних
            cur = mysql.connection.cursor()
            cur.execute(
                "INSERT INTO equipment (name, description, image, category_id) VALUES (%s, %s, %s, %s)",
                (name, description, image_filename, category_id)
            )
            mysql.connection.commit()
            cur.close()

            return redirect(url_for('add_equipment'))

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM categories")
    categories = cur.fetchall()
    cur.close()
    return render_template('add-products.html', categories=categories)

@app.route('/add-post', methods=['GET', 'POST'])
def add_post():
    if request.method == 'POST':
        title = request.form['title']
        intro = request.form['intro']
        content = request.form['content']
        photo = request.files['photo']
        
        if photo:
            photo_filename = photo.filename
            photo_path = os.path.join(app.config['POST_PHOTOS_FOLDER'], photo_filename)
            photo.save(photo_path)
        else:
            photo_filename = None

        cur = mysql.connection.cursor()
        cur.execute('INSERT INTO posts (title, intro, content, photo) VALUES (%s, %s, %s, %s)', (title, intro, content, photo_filename))
        mysql.connection.commit()
        cur.close()
        
        return redirect(url_for('add_post'))
    
    return render_template('add-post.html')

@app.route('/send_email', methods=['POST'])
def send_email():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']

        msg = Message(subject='New Contact Form Submission',
                      sender=app.config.get('MAIL_USERNAME'),
                      recipients=['sviatoslab.key@gmail.com'],
                      body=f'Name: {name}\nEmail: {email}\nMessage: {message}')

        return "Повідомлення надіслано успішно!"
    else:
        return "Неправильний метод запиту."

if __name__ == '__main__':
    app.run(debug=True)
