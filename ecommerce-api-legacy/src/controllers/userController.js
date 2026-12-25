const { parseUserId } = require('./validators');

module.exports = function createUserController({ userService }) {
    return {
        async deleteUser(req, res) {
            await userService.deleteUser(parseUserId(req.params.id));
            res.status(200).send('Usuário deletado e matrículas/pagamentos relacionados removidos.');
        },
    };
};
