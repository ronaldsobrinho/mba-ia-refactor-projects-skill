function createErrorHandler({ logger = console } = {}) {
    return function errorHandler(err, req, res, next) {
        if (err.status) {
            return res.status(err.status).send(err.message);
        }

        logger.error(err);
        res.status(500).send('Erro interno');
    };
}

module.exports = { createErrorHandler };
