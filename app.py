from flask import Flask, redirect, Response
from flask_cors import CORS
from flask_openapi3 import OpenAPI, Info, Tag

from core.error_handlers import register_error_handlers
from extensions import db, migrate
from schemas.error_schema import ErrorSchema
from schemas.rent_path import RentIdPath
from schemas.rent_schema import (
    CancelRentResponseSchema,
    DeleteRentResponseSchema,
    ReactivateRentResponseSchema,
    RentListViewSchema,
    RentViewSchema,
)


def create_app():
    info = Info(title="Trampoline Rental API", version="0.0.1")
    app = OpenAPI(__name__, info=info)
    CORS(app)#Somente em desenvolvimento

    home_tag = Tag(name="Documentação", description="Seleção de documentação: Swagger, Redoc ou RapiDoc")
    rent_tag = Tag(name="Rent", description="Registro, consulta e cancelamento de aluguéis de trampolins")

    app.config.from_pyfile('config.py')

    db.init_app(app)
    migrate.init_app(app, db)

    # para migration
    from models.rent import Rent

    from schemas.rent_schema import RentSchema
    from services.rent_service import RentService

    service = RentService()

    @app.get('/', tags=[home_tag])
    def home():
        """
            Redireciona a raiz para a documentação interativa da API (OpenAPI).
        """
        return redirect('/openapi')

    @app.post("/rent", tags=[rent_tag], responses={"201": RentViewSchema, "409": ErrorSchema, "500": ErrorSchema, }, )
    def add_rent(body: RentSchema):
        """
            Registra um aluguel (corpo: application/json).
        """
        return service.add_rent(body)

    @app.get("/rent", tags=[rent_tag], responses={"200": RentListViewSchema, "500": ErrorSchema}, )
    def get_all():
        """
            Retorna os aluguéis cadastrados (ativos e cancelados).
        """
        return service.get_all()

    @app.get("/rent/<int:rent_id>", tags=[rent_tag],
             responses={"200": RentViewSchema, "400": ErrorSchema, "404": ErrorSchema, "500": ErrorSchema, }, )
    def get_by_id(path: RentIdPath):
        """
            Consulta o aluguel pelo id
        """
        return service.get_by_id(path.rent_id)

    @app.patch("/rent/<int:rent_id>", tags=[rent_tag],
                responses={"200": CancelRentResponseSchema, "400": ErrorSchema, "404": ErrorSchema,
                           "500": ErrorSchema, }, )
    def cancel_by_id(path: RentIdPath):
        """
            Cancela o aluguel pelo id
        """
        return service.cancel_by_id(path.rent_id)

    @app.patch("/rent/<int:rent_id>/reactivate", tags=[rent_tag],
               responses={"200": ReactivateRentResponseSchema, "400": ErrorSchema, "404": ErrorSchema,
                          "409": ErrorSchema, "500": ErrorSchema, }, )
    def reactivate_by_id(path: RentIdPath):
        """
            Reagenda o aluguel cancelado pelo id
        """
        return service.reactivate_by_id(path.rent_id)

    @app.delete("/rent/<int:rent_id>", tags=[rent_tag],
                responses={"200": DeleteRentResponseSchema, "404": ErrorSchema, "500": ErrorSchema, }, )
    def delete_by_id(path: RentIdPath):
        """
            Exclui o aluguel pelo id
        """
        return service.delete_by_id(path.rent_id)

    register_error_handlers(app)

    return app


if __name__ == '__main__':
    create_app().run(debug=True)
