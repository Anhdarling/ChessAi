import flet as ft
from ui.board import ChessBoard

def main(page: ft.Page):
    page.title = "Chess AI"
    page.window.width = 900
    page.window.height = 700
    page.bgcolor = ft.Colors.BROWN_900
    page.padding = 0

    board = ChessBoard(page)

    page.add(
        ft.Row(
            controls=[board],
            alignment=ft.MainAxisAlignment.CENTER,
        )
    )

ft.app(target=main)