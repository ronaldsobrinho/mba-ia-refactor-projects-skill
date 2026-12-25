class AppError extends Error {
    constructor(message, status = 400) {
        super(message);
        this.status = status;
    }
}

function errorHandler(logger) {
    return (err, req, res, next) => {
        if (err instanceof AppError) {
            return res.status(err.status).send(err.message);
        }
        // Erros do parser de corpo carregam o corpo bruto (senha, cartão): nunca logar.
        if (err.status >= 400 && err.status < 500) {
            return res.status(err.status).send('Bad Request');
        }
        logger.error(err.stack);
        res.status(500).send('Erro interno');
    };
}

module.exports = { AppError, errorHandler };
