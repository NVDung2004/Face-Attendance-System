package org.example.faceattendancesystem.service.impl;
import org.example.faceattendancesystem.dto.LoginRequestDTO;
import org.example.faceattendancesystem.dto.LoginResponeDTO;
import lombok.extern.slf4j.Slf4j;
import org.example.faceattendancesystem.dto.RegisterRequestDTO;
import org.example.faceattendancesystem.dto.RegisterResponeDTO;
import org.example.faceattendancesystem.entity.Department;
import org.example.faceattendancesystem.entity.Positions;
import org.example.faceattendancesystem.enums.Role;
import org.example.faceattendancesystem.enums.Status;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.mapper.RegisterMapper;
import org.example.faceattendancesystem.repository.DepartmentRepository;
import org.example.faceattendancesystem.repository.PositionRepository;
import org.example.faceattendancesystem.security.JwtAuthenticationFilter;
import org.example.faceattendancesystem.security.JwtTokenProvider;
import org.example.faceattendancesystem.service.UserService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.example.faceattendancesystem.repository.UsersRepository;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.mapper.UserMapper;



@Slf4j
@Service//Tự động scan, tạo bean nên khi khai báo mình sẽ tạo ra 1 objects lưu vào container khi muốn sử dụng objects của repo thì @autowired theo đug kiểu dữ liệu đó là sẽ moi objects đó ra được
public class UserServiceImpl implements UserService {

    @Autowired
    private UsersRepository usersRepository;// lấy object đã đăng ký đó ra dùng.
    @Autowired
    private PositionRepository positionRepository;
    @Autowired
    private DepartmentRepository departmentRepository;
    @Autowired
    private PasswordEncoder passwordEncoder;
    @Autowired
    private JwtTokenProvider jwtTokenProvider;
    @Autowired
    private AuthenticationManager authenticationManager;
    @Override // khi implenments từ file service phải overide method do method đang là abstract
    public LoginResponeDTO login(LoginRequestDTO request)
    {
            //tạo object Spring dùng tạm để giữ thông tin đăng nhập.
        var authToken = new UsernamePasswordAuthenticationToken(
                request.getLoginId(), // username (email / sdt / mã nhân viên)
                request.getPassword() //  password
        );
        // Gọi AuthenticationManager để xác thực
        Authentication authentication = authenticationManager.authenticate(authToken);
        CustomUserDetailsImpl details = (CustomUserDetailsImpl) authentication.getPrincipal();//ép chuôi bên vế phải thành dạng objects CustomUserDetailsImpl
        //->CustomUserDetailsImpl details=CustomUserDetailsImpl Usersdetail;
        Users user = details.getUser();
        String token = jwtTokenProvider.generateToken( user);
        LoginResponeDTO response = UserMapper.toLoginResponseDTO(user,token);// gắn những giá trị từ entity(table) qua cho responseDTO của mapper nhằm khai báo những filed cần thiết trả vêf repsonse
        return response;
    }

    @Override
    public RegisterResponeDTO register(RegisterRequestDTO request){
        if(usersRepository.findByEmail(request.getEmail()).isPresent()) {
            throw new RuntimeException("Email đã tồn tại trong công ty");
        }
        if (usersRepository.existsByPhoneNumber(request.getPhoneNumber())) {
            throw new RuntimeException("Số điện thoại đã tồn tại trong công ty");
        }

        Positions position = positionRepository.findByName(request.getPositionName())
                .orElseThrow(() -> new RuntimeException("Position không tồn tại"));
        Department department = departmentRepository.findByName(request.getDepartmentName())
                .orElseThrow(() -> new RuntimeException("Department not found"));


        //Tạo entity user mới
        Users user = new Users();
        String encoded =passwordEncoder.encode((request.getPassword()));//mã hoá password
        user.setPassword(encoded);


        user.setFullName(request.getFullName());
        user.setEmail(request.getEmail());
        String randomCode = "EMP" + System.currentTimeMillis(); // sinh ra random code cho nhân viên
        user.setEmployeeCode(randomCode);
        user.setPhoneNumber(request.getPhoneNumber());
        user.setPosition(position);
        user.setRole(Role.EMPLOYEE);
        user.setStatus(Status.ACTIVATED);
        // Lưu vào DB trước khi map sang DTO
        Users savedUser = usersRepository.save(user);

        RegisterResponeDTO response = RegisterMapper.toRegisterResponseDTO(savedUser);
        return response;

    }

}
