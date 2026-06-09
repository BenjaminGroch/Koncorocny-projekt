from flask_wtf import FlaskForm
from wtforms import StringField, DecimalField, SelectField, TextAreaField, SubmitField, PasswordField
from wtforms.validators import DataRequired, Length, NumberRange
from flask_wtf.file import FileField, FileAllowed
from wtforms.validators import DataRequired, Email, EqualTo, Length

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Log in')

class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=2, max=30)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm password',
                                     validators=[DataRequired(), EqualTo('password', message='Heslá sa nezhodujú')])
    submit = SubmitField('Register')

class DevlogForm(FlaskForm):
    name = StringField('Game name', validators=[DataRequired(), Length(min=2, max=40)])
    description = StringField('Game description', validators=[DataRequired(), Length(min=10, max=300)])
    obrazok = FileField(
        "Picture",
        validators=[FileAllowed(['jpg', 'png', 'jpeg', 'webp'], "Povolené formáty: jpg, png, jpeg, webp")]
    )
    
    submit = SubmitField("Add game")

class LogForm(FlaskForm):
    log_name = StringField('Name of the log', validators=[DataRequired(), Length(min=2, max=40)])
    log_text = StringField('Text', validators=[DataRequired(), Length(min=10, max=300)])
    obrazok = FileField(
        "Picture",
        validators=[FileAllowed(['jpg', 'png', 'jpeg', 'webp'], "Povolené formáty: jpg, png, jpeg, webp")]
    )
    
    submit = SubmitField("Add log")
