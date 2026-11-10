# The tools we need:
# - Flask creates the web app
# - render_template shows an HTML page from the templates folder
# - request reads what the user typed into a form or the web address
# - redirect and url_for send the user to another page

from flask import Flask, render_template, request, redirect, url_for


# Flask-SQLAlchemy lets us save and read data from the database using Python

from flask_sqlalchemy import SQLAlchemy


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
    id = db.Column(db.Integer, primary_key=True)            # Unique number for each ticket, given automatically
    name = db.Column(db.String(100))                        # Customer's name (up to 100 characters)
    email = db.Column(db.String(100))                       # Customer's email address
    subject = db.Column(db.String(150))                     # Short title of the problem
    description = db.Column(db.Text)                        # Full description of the problem (long text)
    status = db.Column(db.String(20), default='Open')       # Open, In Progress or Resolved - starts as Open


# Create the Ticket table in the database if it does not already exist.
# Existing tickets are not deleted when the app restarts.
with app.app_context():
    db.create_all()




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
            description=request.form['description']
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

@app.route('/tickets')
def list_tickets():
                                                                        # Read the filter from the web address; if there isn't one, show all tickets
    show = request.args.get('show', 'all')

    if show == 'resolved':
                                                                        # Only tickets marked Resolved
        tickets = Ticket.query.filter_by(status='Resolved').all()
    elif show == 'unresolved':
                                                                        # Every ticket that is not Resolved (Open and In Progress)
        tickets = Ticket.query.filter(Ticket.status != 'Resolved').all()
    else:
                                                                        # All tickets
        tickets = Ticket.query.all()
                                                                        # Send the tickets and the chosen filter to the page
    return render_template('tickets.html', tickets=tickets, show=show)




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
        ticket.status = request.form['status']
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