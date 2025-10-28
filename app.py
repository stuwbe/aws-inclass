from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)


app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://admin:password@database-1.c6rysm0w412b.us-east-1.rds.amazonaws.com/library_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key-here'

db = SQLAlchemy(app)

# book model
class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    year_published = db.Column(db.Integer, nullable=True)
    
    def __repr__(self):
        return f'<Book {self.title}>'

# making my tables
with app.app_context():
    db.create_all()

# add routes 
@app.route('/')
def index():
    return redirect(url_for('get_books'))

@app.route('/books')
def get_books():
    books = Book.query.all()
    return render_template('list_books.html', books=books)

@app.route('/add-book', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        price = request.form['price']
        year_published = request.form.get('year_published')
        
        if not title or not author or not price:
            flash('Please fill in all required fields', 'error')
            return redirect(url_for('add_book'))
        
        try:
            new_book = Book(
                title=title,
                author=author,
                price=float(price),
                year_published=int(year_published) if year_published else None
            )
            db.session.add(new_book)
            db.session.commit()
            flash('Book added successfully!', 'success')
            return redirect(url_for('get_books'))
        except ValueError:
            flash('Please enter valid numbers for price and year', 'error')
            return redirect(url_for('add_book'))
        except Exception as e:
            flash(f'Error adding book: {str(e)}', 'error')
            return redirect(url_for('add_book'))
    
    return render_template('add_book.html')

@app.route('/update-book/<int:id>', methods=['GET', 'POST'])
def update_book(id):
    book = Book.query.get_or_404(id)
    
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        price = request.form['price']
        year_published = request.form.get('year_published')
        
        if not title or not author or not price:
            flash('Please fill in all required fields', 'error')
            return redirect(url_for('update_book', id=id))
        
        try:
            book.title = title
            book.author = author
            book.price = float(price)
            book.year_published = int(year_published) if year_published else None
            db.session.commit()
            flash('Book updated successfully!', 'success')
            return redirect(url_for('get_books'))
        except ValueError:
            flash('Please enter valid numbers for price and year', 'error')
            return redirect(url_for('update_book', id=id))
        except Exception as e:
            flash(f'Error updating book: {str(e)}', 'error')
            return redirect(url_for('update_book', id=id))
    
    return render_template('update_book.html', book=book)


@app.route('/delete-book/<int:id>')
def delete_book(id):
    book = Book.query.get_or_404(id)
    try:
        db.session.delete(book)
        db.session.commit()
        flash('Book deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting book: {str(e)}', 'error')
    return redirect(url_for('get_books'))

if __name__ == '__main__':
    app.run(debug=True)