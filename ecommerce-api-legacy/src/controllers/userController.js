const { AppError } = require('../middlewares/errorHandler');

module.exports = function createUserController({ userService }) {
    return {
        async deleteUser(req, res) {
            const id = Number(req.params.id);
            if (!Number.isInteger(id) || id <= 0) {
                throw new AppError('Bad Request', 400);
            }

            await userService.deleteUser(id);
            res.status(200).send('Usuário deletado e matrículas/pagamentos relacionados removidos.');
        },
    };
};
