import flet as ft
import chess
from engine.ai import ChessAI

LIGHT_SQUARE_COLOR = "#EEEED2"
DARK_SQUARE_COLOR = "#769656"
SELECTED_SQUARE_COLOR = "#F6F669"
LEGAL_MOVE_SQUARE_COLOR = "#96BC4B"
SQUARE_SIZE = 70

PIECE_UNICODE = {
    "P": "♙", "N": "♘", "B": "♗", "R": "♖", "Q": "♕", "K": "♔",
    "p": "♟", "n": "♞", "b": "♝", "r": "♜", "q": "♛", "k": "♚",
}


class ChessBoard(ft.Column):
    def __init__(self, page: ft.Page):
        super().__init__()
        self._page = page
        self.board = chess.Board()
        self.ai = ChessAI(level=2)
        self.selected_square = None
        self.legal_destinations: set[int] = set()

        self.status_text = ft.Text(
            value="Luot: Trang",
            size=20,
            weight=ft.FontWeight.BOLD,
            color=ft.Colors.WHITE,
        )

        self.level_dropdown = ft.Dropdown(
            value="2",
            width=230,
            options=[
                ft.dropdown.Option("1", "Nguoi moi  (Elo ~800)"),
                ft.dropdown.Option("2", "Trung binh (Elo ~1200)"),
                ft.dropdown.Option("3", "Nguoi kha  (Elo ~1800)"),
                ft.dropdown.Option("4", "Tuyen thu  (Elo ~2400)"),
            ],
        )
        self.level_dropdown.on_change = self._on_level_change

        self.squares: list[list[ft.Container]] = []
        board_grid = self._build_board_grid()

        self.controls = [
            ft.Row(
                controls=[
                    ft.ElevatedButton(
                        "Van moi",
                        on_click=self.on_new_game,
                        bgcolor=ft.Colors.GREEN_700,
                        color=ft.Colors.WHITE,
                    ),
                    ft.ElevatedButton(
                        "Di lai",
                        on_click=self.on_undo_move,
                        bgcolor=ft.Colors.ORANGE_700,
                        color=ft.Colors.WHITE,
                    ),
                    self.level_dropdown,
                ],
                alignment=ft.MainAxisAlignment.START,
                spacing=12,
            ),
            self.status_text,
            board_grid,
        ]
        self.spacing = 10

        self._update_status()
        self._refresh_board()

    # ---------- Build UI ----------

    def _build_board_grid(self) -> ft.Column:
        rows = []
        self.squares = []
        for row in range(8):
            row_controls = []
            for col in range(8):
                container = self._create_square_container(row, col)
                row_controls.append(container)
            self.squares.append(row_controls)
            rows.append(ft.Row(controls=row_controls, spacing=0))
        return ft.Column(controls=rows, spacing=0)

    def _create_square_container(self, row: int, col: int) -> ft.Container:
        square = self._coord_to_square(row, col)
        return ft.Container(
            width=SQUARE_SIZE,
            height=SQUARE_SIZE,
            bgcolor=self._get_square_base_color(row, col),
            alignment=ft.Alignment(0, 0),
            border=ft.border.all(0.5, ft.Colors.BLACK),
            content=ft.Text(
                value="",
                size=36,
                text_align=ft.TextAlign.CENTER,
            ),
            on_click=lambda e, r=row, c=col, s=square: self.on_square_click(r, c, s),
        )

    # ---------- Helper ----------

    @staticmethod
    def _coord_to_square(row: int, col: int) -> int:
        return (7 - row) * 8 + col

    @staticmethod
    def _square_to_coord(square: int) -> tuple[int, int]:
        return 7 - square // 8, square % 8

    def _get_square_base_color(self, row: int, col: int) -> str:
        return DARK_SQUARE_COLOR if (row + col) % 2 else LIGHT_SQUARE_COLOR

    def _get_square_color(self, square: int, row: int, col: int) -> str:
        if self.selected_square is not None and square == self.selected_square:
            return SELECTED_SQUARE_COLOR
        if square in self.legal_destinations:
            return LEGAL_MOVE_SQUARE_COLOR
        return self._get_square_base_color(row, col)

    def _get_piece_text(self, square: int) -> str:
        piece = self.board.piece_at(square)
        return PIECE_UNICODE.get(piece.symbol(), "") if piece else ""

    # ---------- Refresh ----------

    def _refresh_board(self) -> None:
        for row in range(8):
            for col in range(8):
                square = self._coord_to_square(row, col)
                container = self.squares[row][col]
                text_ctrl = container.content

                if isinstance(text_ctrl, ft.Text):
                    piece = self.board.piece_at(square)
                    text_ctrl.value = self._get_piece_text(square)
                    if piece:
                        if piece.color == chess.WHITE:
                            text_ctrl.color = "#FFFFFF"
                            text_ctrl.style = ft.TextStyle(
                                shadow=ft.BoxShadow(
                                    blur_radius=4,
                                    spread_radius=1,
                                    color="#000000",
                                    offset=ft.Offset(1, 1),
                                )
                            )
                        else:
                            text_ctrl.color = "#1a1a2e"
                            text_ctrl.style = ft.TextStyle(
                                shadow=ft.BoxShadow(
                                    blur_radius=2,
                                    spread_radius=1,
                                    color="#888888",
                                    offset=ft.Offset(1, 1),
                                )
                            )
                    else:
                        text_ctrl.color = None
                        text_ctrl.style = None

                container.bgcolor = self._get_square_color(square, row, col)

        if self._page:
            self._page.update()

    # ---------- Click ----------

    def on_square_click(self, row: int, col: int, square: int) -> None:
        if self.board.is_game_over():
            return
        if self.board.turn == chess.BLACK:
            return

        piece = self.board.piece_at(square)

        if self.selected_square is None:
            if piece is None or piece.color != chess.WHITE:
                return
            self._select_square(square)
            return

        if square == self.selected_square:
            self._clear_selection()
            self._refresh_board()
            return

        move = chess.Move(self.selected_square, square)

        src_piece = self.board.piece_at(self.selected_square)
        if src_piece and src_piece.piece_type == chess.PAWN:
            if chess.square_rank(self.selected_square) == 6 and chess.square_rank(square) == 7:
                move = chess.Move(self.selected_square, square, promotion=chess.QUEEN)

        if move in self.board.legal_moves:
            self._make_player_move(move)
        else:
            if piece is not None and piece.color == chess.WHITE:
                self._select_square(square)

    def _select_square(self, square: int) -> None:
        self.selected_square = square
        self.legal_destinations = {
            m.to_square for m in self.board.legal_moves if m.from_square == square
        }
        self._refresh_board()

    def _clear_selection(self) -> None:
        self.selected_square = None
        self.legal_destinations.clear()

    # ---------- Moves ----------

    def _make_player_move(self, move: chess.Move) -> None:
        self.board.push(move)
        self._clear_selection()
        self._update_status()
        self._refresh_board()
        if not self.board.is_game_over():
            self._make_ai_move()

    def _make_ai_move(self) -> None:
        if self.board.is_game_over():
            return
        self.status_text.value = "AI dang suy nghi..."
        self._page.update()
        move = self.ai.get_best_move(self.board)
        if move:
            self.board.push(move)
        self._update_status()
        self._refresh_board()

    # ---------- Buttons ----------

    def on_new_game(self, e) -> None:
        self.board = chess.Board()
        self._clear_selection()
        self._update_status()
        self._refresh_board()

    def on_undo_move(self, e) -> None:
        if len(self.board.move_stack) >= 1:
            self.board.pop()
        if len(self.board.move_stack) >= 1:
            self.board.pop()
        self._clear_selection()
        self._update_status()
        self._refresh_board()

    def _on_level_change(self, e) -> None:
        self.ai.set_level(int(e.control.value))
        self.status_text.value = "Cap do: " + self.ai.level_name
        self._page.update()

    # ---------- Status ----------

    def _update_status(self) -> None:
        if self.board.is_game_over():
            if self.board.is_checkmate():
                winner = "Den" if self.board.turn == chess.WHITE else "Trang"
                self.status_text.value = "Chieu bi! " + winner + " thang!"
            elif self.board.is_stalemate():
                self.status_text.value = "Het nuoc di - Hoa!"
            elif self.board.is_insufficient_material():
                self.status_text.value = "Hoa vi thieu quan!"
            else:
                self.status_text.value = "Hoa!"
        else:
            player = "Trang" if self.board.turn == chess.WHITE else "Den"
            self.status_text.value = "Luot: " + player

        if self._page:
            self._page.update()