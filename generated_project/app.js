(function() {
    // Variables for game state
    let currentPlayer = 'X';
    const board = ['', '', '', '', '', '', '', '', ''];
    let winner = null;

    // Function to initialize the game
    function initializeGame() {
        // Reset the board and update the DOM
        for (let i = 0; i < board.length; i++) {
            board[i] = '';
        }
        winner = null;
        currentPlayer = 'X';
        updateBoard();
        updateStatus(`Current player: ${currentPlayer}`);
    }

    // Function to make a move
    function makeMove(cellIndex) {
        if (!board[cellIndex] && !winner) {  // Check if the cell is empty and no winner yet
            board[cellIndex] = currentPlayer;
            checkWinner();
            currentPlayer = currentPlayer === 'X' ? 'O' : 'X'; // Switch players
            updateBoard();
            if (!winner) {
                updateStatus(`Current player: ${currentPlayer}`);
            }
        }
    }

    // Function to check for a winner
    function checkWinner() {
        const winningCombinations = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8], // rows
            [0, 3, 6], [1, 4, 7], [2, 5, 8], // columns
            [0, 4, 8], [2, 4, 6] // diagonals
        ];

        for (let combination of winningCombinations) {
            const [a, b, c] = combination;
            if (board[a] && board[a] === board[b] && board[a] === board[c]) {
                winner = board[a];
                updateStatus(`Winner: ${winner}`);
                return;
            }
        }
        if (!board.includes('')) {
            updateStatus('It’s a draw!');
        }
    }

    // Function to reset the game
    function resetGame() {
        initializeGame();
    }

    // Function to update the board in the HTML DOM
    function updateBoard() {
        const cells = document.querySelectorAll('.cell');
        cells.forEach((cell, index) => {
            cell.textContent = board[index];
        });
    }

    // Function to update the status message in the HTML DOM
    function updateStatus(message) {
        const statusDisplay = document.getElementById('status');
        statusDisplay.textContent = message;
    }

    // Expose functions to the global scope for use in the HTML
    window.initializeGame = initializeGame;
    window.makeMove = makeMove;
    window.resetGame = resetGame;
})();