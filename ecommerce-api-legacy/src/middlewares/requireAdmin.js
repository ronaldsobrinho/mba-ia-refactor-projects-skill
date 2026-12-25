const asyncHandler = require('./asyncHandler');
const { AppError } = require('./errorHandler');

module.exports = function createRequireAdmin({ userModel, authService }) {
    return asyncHandler(async (req, res, next) => {
        const [scheme, token] = (req.headers.authorization || '').split(' ');
        const userId = scheme === 'Bearer' && token ? authService.readToken(token) : null;
        const user = userId ? await userModel.findById(userId) : null;

        if (!user) throw new AppError('Autenticação obrigatória', 401);
        if (user.role !== 'admin') throw new AppError('Acesso restrito a administradores', 403);

        req.user = user;
        next();
    });
};
