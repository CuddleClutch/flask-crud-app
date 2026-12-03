from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length, Optional


class ItemForm(FlaskForm):
    name = StringField(
        'Name',
        validators=[DataRequired(message='Name is required.'),
                    Length(max=100, message='Name must be 100 characters or fewer.')],
    )
    description = TextAreaField(
        'Description',
        validators=[Length(max=1000, message='Description must be 1000 characters or fewer.')],
    )
    category = StringField(
        'Category',
        validators=[Optional(),
                    Length(max=50, message='Category must be 50 characters or fewer.')],
    )
    submit = SubmitField('Save Item')
