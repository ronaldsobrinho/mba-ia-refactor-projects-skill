const { AppError } = require('../middlewares/errorHandler');

module.exports = function createAuthController({ userModel, authService }) {
    return {
        async login(req, res) {
            const { eml: email, pwd: password } = req.body;
            if (!email || !authService.isValidPasswordInput(password)) {
                return res.status(400).send('Bad Request');
            }

            const user = await userModel.findByEmail(email);
            if (!user || !authService.verifyPassword(password, user.pass)) {
                throw new AppError('Credenciais inválidas', 401);
            }

            const token = authService.issueToken(user.id);
            res.status(200).json({ msg: 'Sucesso', token });
        },
    };
};
