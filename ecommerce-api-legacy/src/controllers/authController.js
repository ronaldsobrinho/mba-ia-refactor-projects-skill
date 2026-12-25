const { AppError } = require('../middlewares/errorHandler');
const { parseLogin } = require('./validators');

module.exports = function createAuthController({ userModel, authService }) {
    return {
        async login(req, res) {
            const { email, password } = parseLogin(req.body);

            const user = await userModel.findByEmail(email);
            if (!user || !authService.verifyPassword(password, user.pass)) {
                throw new AppError('Credenciais inválidas', 401);
            }

            const token = authService.issueToken(user.id);
            res.status(200).json({ msg: 'Sucesso', token });
        },
    };
};
