from flask import Flask,render_template,redirect,request,url_for,session,flash
import os
from dotenv import load_dotenv
from flask_mysqldb import MySQL
import re 
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()

app =Flask(__name__)
app.secret_key=os.getenv("SECRET_KEY")


# DATABASE Connection
app.config['MYSQL_HOST']=os.getenv('DB_HOST')
app.config['MYSQL_USER']=os.getenv('DB_USER')
app.config['MYSQL_DB']=os.getenv('DB_NAME')
app.config['MYSQL_PASSWORD']=os.getenv('DB_PASSWORD')

mysql =MySQL(app)


@app.route('/')
def home():
    return render_template('home.html')

@app.route('/register',methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email= request.form['email']
        password =request.form['password']

        if not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            flash("invalid email")
            return redirect(url_for('register'))
        
        hashed_pw =generate_password_hash(password)

        cur =mysql.connection.cursor()
        cur.execute("INSERT INTO users (name,email,password) VALUES(%s,%s,%s)",(name,email,hashed_pw))
        mysql.connection.commit()
        flash("Registreted Successfully")
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login',methods=['POST','GET'])
def login():

    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cur =mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s",(email,))
        user= cur.fetchone()

        if user and check_password_hash(user[3],password):
            session['user_id']=user[0]
            session['name']=user[1]
            return redirect(url_for('dashboard'))
        else:
            flash("Email not found OR password wrong")
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    cur =mysql.connection.cursor()
    cur.execute('SELECT * FROM notes WHERE user_id =%s',(session['user_id'],))
    notes = cur.fetchall()


    return render_template('dashboard.html',notes=notes )

@app.route('/add',methods =['GET','POST'])
def add():
    if request.method == 'POST':
        title= request.form['title']
        content =request.form['content']

        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO  notes (user_id,title,content) VALUES(%s,%s,%s)",(session['user_id'],title,content))
        mysql.connection.commit()
        flash("Note Added")
        return redirect (url_for('dashboard'))
    return render_template('add_note.html')

@app.route('/edit/<int:id>',methods=['GET','POST'])
def edit(id):
    cur = mysql.connection.cursor()

    if request.method == 'POST':
        title =request.form['title']
        content =request.form['content']
        cur.execute("UPDATE notes SET title=%s, content=%s WHERE id=%s AND user_id=%s",(title, content, id, session['user_id']))
        mysql.connection.commit()
        return redirect(url_for('dashboard'))
    
    cur.execute("SELECT * FROM notes WHERE id=%s ",(id,))
    note=cur.fetchone()
    return render_template('edit_note.html',note=note)


@app.route('/delete/<int:id>')
def delete(id):
    cur =mysql.connection.cursor()
    cur.execute("DELETE FROM notes WHERE id=%s",(id,))
    mysql.connection.commit()
    return redirect(url_for('dashboard'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ =="__main__":
    app.run(debug=True)




