from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from bson.objectid import ObjectId
from datetime import datetime
from flask import session

app = Flask(__name__)
app.secret_key = "blog_secret_key"


# MongoDB connection
client = MongoClient(
    "mongodb+srv://reshh:Emma123@cluster.xoszqa5.mongodb.net/?appName=Cluster"
)
db = client.blogDB
posts = db.posts

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == 'admin' and password == 'admin123':
            session['admin'] = True
            return redirect(url_for('admin'))
        else:
            return render_template('login.html', error="Invalid credentials")

    return render_template('login.html')


@app.route('/')
def index():
    query = request.args.get('q')

    if query:
        all_posts = list(posts.find({
            '$or': [
                {'title': {'$regex': query, '$options': 'i'}},
                {'content': {'$regex': query, '$options': 'i'}}
            ]
        }))
    else:
        all_posts = list(posts.find())

    return render_template('index.html', posts=all_posts)

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    # 🔐 PROTECTION GOES HERE
    if not session.get('admin'):
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']

        posts.insert_one({
            'title': title,
            'content': content,
            'created_at': datetime.now()
        })

        return redirect(url_for('index'))

    return render_template('admin.html')


@app.route('/delete/<post_id>')
def delete_post(post_id):
    # 🔐 PROTECTION GOES HERE
    if not session.get('admin'):
        return redirect(url_for('login'))

    posts.delete_one({'_id': ObjectId(post_id)})
    return redirect(url_for('index'))


@app.route('/edit/<post_id>', methods=['GET', 'POST'])
def edit_post(post_id):
    # 🔐 PROTECTION GOES HERE
    if not session.get('admin'):
        return redirect(url_for('login'))

    post = posts.find_one({'_id': ObjectId(post_id)})

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']

        posts.update_one(
            {'_id': ObjectId(post_id)},
            {'$set': {'title': title, 'content': content}}
        )
        return redirect(url_for('index'))

    return render_template('edit.html', post=post)


@app.route('/logout')
def logout():
    session.pop('admin', None)
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)

