from flask import Blueprint, render_template, request, redirect, url_for, flash, session

sector_bp = Blueprint('sector', __name__, url_prefix='/api/sectors')

@sector_bp.route('/', methods=['GET'])
def index():
    """obtener el listado de sectores"""
    

@sector_bp.route('/<int:sector_id>', methods=['GET'])
def get_sector(sector_id):
    """obtener un sector específico"""
    

