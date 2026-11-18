# The tools we need:
# - Flask creates the web app
# - render_template shows an HTML page from the templates folder
# - request reads what the user typed into a form or the web address
# - redirect and url_for send the user to another page

from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from init_db import initialize_if_missing
from datetime import datetime

# Create the web app

app = Flask(__name__)


# Tell the app where the database is: a file called tickets.db
# (this is created automatically if it does not exist yet)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tickets.db'


# Connect the database to the app

db = SQLAlchemy(app)




####################
# The Ticket table: 
# A plan for how each ticket is stored.
# Each line below is one column in the table, like a column in a spreadsheet.

class Ticket(db.Model):
    __tablename__ = 'ticket'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)   # Unique number for each ticket, given automatically
    name = db.Column(db.String(100), nullable=False)                   # Customer's name (up to 100 characters)
    email = db.Column(db.String(254), nullable=False)                  # Customer's email address
    subject = db.Column(db.String(255), nullable=False)                # Short title of the problem
    description = db.Column(db.Text, nullable=False)                   # Full description of the problem (long text)

    status = db.Column(db.String(20), nullable=False, default='Open')  # Open, In Progress or Resolved - starts as Open
    priority = db.Column(db.String(10), nullable=False, default='Low') # High or Low

    created_at = db.Column(                                            # Ticket creation time
        db.DateTime,
        nullable=False,
        default=datetime.now
    )

    resolved_at = db.Column(db.DateTime, nullable=True)                # Ticket resolution time

   


# Create the Ticket table, and sample data, if it does not already exist.
# If the Ticket table exists then do nothing.
with app.app_context():
    initialize_if_missing()




####################
# HELP PAGE 
# Shows the main page explaining the support service.

@app.route('/')
def help_me():
    return render_template('help.html')




######################
# SUBMIT A TICKET
# GET  = the user opens the page, so we show the empty form.
# POST = the user clicks Submit, so we save the new ticket.

@app.route('/new', methods=['GET', 'POST'])
def new_ticket():
    if request.method == 'POST':                                # Create a new ticket using what the user typed into the form
        ticket = Ticket(
            name=request.form['name'],
            email=request.form['email'],
            subject=request.form['subject'],
            description=request.form['description'],
            priority=request.form['priority']
        )
                                                                # Add the ticket to the database and save it
        db.session.add(ticket)
        db.session.commit()
                                                                # Send the user to the list of tickets
                                                                # (this also stops the ticket being submitted twice if the page is refreshed)
        return redirect(url_for('list_tickets'))
                                                                # If the form has not been submitted yet, just show the empty form
    return render_template('new_ticket.html')


# @app.@app.route('/tickets')
# def list_tickets():
#    tickets = Ticket.query.all()
#    return render_template('tickets.html', tickets=tickets)

########################
# VIEW TICKETS
# Shows the list of tickets. The user can filter the list using links
# that add ?show=resolved or ?show=unresolved to the web address.
# Pagination added. 10 tickets display by default, allowing the user to navigate the different page results.

@app.route('/tickets')

@app.route('/tickets')
def list_tickets():
    # Read the filter and page number from the web address
    show = request.args.get('show', 'all')
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '').strip()

    # Build the query based on the selected filter
    if show == 'resolved':
        # Only tickets marked Resolved
        query = Ticket.query.filter_by(status='Resolved')
    elif show == 'unresolved':
        # Every ticket that is not Resolved (Open and In Progress)
        query = Ticket.query.filter(Ticket.status != 'Resolved')
    else:
        # All tickets
        query = Ticket.query
    
    # If a search query is provided, filter the tickets by subject
    if search:
        query = query.filter(Ticket.subject.ilike(f'%{search}%'))

    # Retrieve only 10 tickets per page, ordered by ID
    pagination = query.order_by(Ticket.id).paginate(
        page=page,
        per_page=10,
        error_out=False
    )

    # Get the tickets for the current page
    tickets = pagination.items

    # Send the tickets, selected filter and pagination to the HTML page
    return render_template(
        'tickets.html',
        tickets=tickets,
        show=show,
        pagination=pagination,
        search=search
    )



#########################
# TICKET DETAIL
# Shows all the information for one ticket.
# The ticket number comes from the web address, e.g. /ticket/3 shows ticket 3

@app.route('/ticket/<int:id>')
def ticket_detail(id):
                                                                    # Find the ticket, or show a "Not Found" page if that number does not exist
    ticket = Ticket.query.get_or_404(id)
    return render_template('ticket_detail.html', ticket=ticket)




########################
# EDIT A TICKET
# GET  = show the form already filled in with the ticket's current details.
# POST = save the changes the user made, including the status.

@app.route('/ticket/<int:id>/edit', methods=['GET', 'POST'])
def edit_ticket(id):
                                                                    # Find the ticket being edited, or show "Not Found"
    ticket = Ticket.query.get_or_404(id)
    if request.method == 'POST':
                                                                    # Replace the ticket's details with what is now in the form
        ticket.name = request.form['name']
        ticket.email = request.form['email']
        ticket.subject = request.form['subject']
        ticket.description = request.form['description']
        new_status = request.form['status']

        if new_status == 'Resolved' and ticket.status != 'Resolved':
            ticket.resolved_at = datetime.now()
        elif new_status != 'Resolved':
            ticket.resolved_at = None
        ticket.status = new_status

        ticket.priority = request.form['priority']
                                                                    # Save the changes (no db.session.add needed - the ticket is already in the database)
        db.session.commit()
                                                                    # Go back to the ticket's detail page to see the update
        return redirect(url_for('ticket_detail', id=ticket.id))
                                                                    # If the form has not been submitted yet, show it filled in
    return render_template('edit_ticket.html', ticket=ticket)




#####################
# Start the app when this file is run with: python app.py
# debug=True shows helpful error messages and reloads the app when code is saved

if __name__ == '__main__':
    app.run(debug=True)