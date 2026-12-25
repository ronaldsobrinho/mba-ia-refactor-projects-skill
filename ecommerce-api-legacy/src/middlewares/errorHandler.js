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
        logger.error(err);
        res.status(500).send('Erro interno');
    };
}

module.exports = { AppError, errorHandler };
